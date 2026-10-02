"""Strict S20 transport and materialization for Raw-News Signal Arena v4.

The module keeps the transport boundary deliberately small: GDELT archive
bytes are validated before parsing, only the pinned PAGE_TITLE/URL surface
guard admits a row, and contestant records contain exactly six fields.  Raw
feeds and provenance are written outside Git by the caller; public return
values and errors contain aggregate metadata only.
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import urllib.request
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

from .gdelt_probe import parse_page_title, safe_surface_hit


GDELT_URL_TEMPLATE = "https://data.gdeltproject.org/gdeltv2/{stamp}.gkg.csv.zip"
RAW_KEYS = ("record_id", "observed_at_utc", "source", "title", "url", "text")
SPLITS = ("development", "tuning", "holdout")
FROZEN_TICKERS = ("INTC", "GILD", "GOOG", "BABA", "BA", "DIS", "T", "WMT", "FDX", "MU")
MAX_CHUNK_BYTES = 48_000
ASCII_WHITESPACE = " \t\r\n\v\f"
CSV_FIELD_LIMIT = 16 * 1024 * 1024
STRICT_READER_POLICY = "strict_utf8_rows"
FIELD_QUARANTINE_READER_POLICY = "field_utf8_quarantine_v1"
RAW_READER_POLICY_KEY = "raw_reader_policy"
ORIGINAL_FREEZE_SHA256 = "34ca2c5e35781a0c04b3232a5e134f428704b454eeb44b7cc25ffbac6a88f4ba"
ORIGINAL_FREEZE_RELATIVE = "experiments/LAB-001-market-loom/manifests/raw-news-v4-s10-freeze.json"
REQUIRED_SCIENTIFIC_PINS = frozenset(
    {
        "src/labflybain/gdelt_probe.py",
        "src/labflybain/common.py",
        "experiments/LAB-001-market-loom/PROTOCOL_V4.md",
        "experiments/LAB-001-market-loom/ALGORITHM_SPEC_V4.md",
        "experiments/LAB-001-market-loom/GOLD_PROMPTS_V4.md",
        "experiments/LAB-001-market-loom/LUNA_PROMPT_V4.md",
        "experiments/LAB-001-market-loom/luna_output_schema_v4.json",
        "experiments/LAB-001-market-loom/SIMPLE_PLAN_V4.md",
        "experiments/LAB-001-market-loom/technical_config_v4.json",
        "experiments/LAB-001-market-loom/raw_news_signal_arena_plan_v4.json",
        "experiments/LAB-001-market-loom/manifests/flywire-v783-lplc2-gf.json",
        "experiments/LAB-001-market-loom/manifests/raw-news-v4-contamination.json",
        "experiments/LAB-001-market-loom/manifests/raw-news-v4-native-guard-mock.json",
        "experiments/LAB-001-market-loom/manifests/raw-news-v4-native-real-attempt.json",
        "experiments/LAB-001-market-loom/manifests/raw-news-v4-offline-recovery.json",
        "experiments/LAB-001-market-loom/manifests/raw-news-v4-selection.json",
        "experiments/LAB-001-market-loom/manifests/raw-news-v4-direct-runtime.json",
    }
)
REQUIRED_AMENDMENT_PINS = frozenset(
    {
        "src/labflybain/raw_news_v4.py",
        "experiments/LAB-001-market-loom/RAW_READER_AMENDMENT_V4.md",
    }
)
csv.field_size_limit(CSV_FIELD_LIMIT)


class RawNewsError(RuntimeError):
    """Safe, stable error with no raw row, URL, title, or provider id."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(code if not detail else f"{code}:{detail}")


@dataclass(frozen=True)
class ArchiveSpec:
    split: str
    stamp: str
    observed_at_utc: str
    url: str

    @property
    def filename(self) -> str:
        return f"{self.stamp}.gkg.csv.zip"


@dataclass(frozen=True)
class ParsedRow:
    provider_id: str
    record: dict[str, object]
    permitted_fingerprint: str
    observed_at_utc: str
    archive_sha256: str
    member: str
    row_number: int
    original_fields: dict[str, str]
    original_line_base64: str | None = None


def canonical_json_bytes(value: object) -> bytes:
    """Serialize the frozen JSON form: compact, sorted, UTF-8, LF terminated."""
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        .encode("utf-8")
        + b"\n"
    )


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(8 * 1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _atomic_write(path: Path, payload: bytes) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    expected = sha256_bytes(payload)
    if path.exists():
        actual = sha256_file(path)
        if actual == expected:
            return "reused"
        raise RawNewsError("existing_output_conflict")
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with temporary.open("xb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except FileExistsError as exc:
        raise RawNewsError("temporary_output_conflict") from exc
    finally:
        temporary.unlink(missing_ok=True)
    return "written"


def _ascii_strip(value: str) -> str:
    return value.strip(ASCII_WHITESPACE)


def _parse_utc(value: str) -> dt.datetime:
    try:
        parsed = dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise RawNewsError("invalid_tick_timestamp") from exc
    return parsed.replace(tzinfo=dt.timezone.utc)


def _stamp_from_timestamp(timestamp: str) -> str:
    return _parse_utc(timestamp).strftime("%Y%m%d%H%M00")


def _expected_ticks(date: str) -> list[str]:
    try:
        start = dt.datetime.strptime(f"{date}T14:15:00Z", "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError as exc:
        raise RawNewsError("invalid_split_date") from exc
    return [
        (start + dt.timedelta(minutes=15 * index)).strftime("%Y-%m-%dT%H:%M:%SZ")
        for index in range(40)
    ]


def verify_frozen_pins(
    repo_root: Path,
    freeze_manifest: Path,
    *,
    expected_freeze_sha256: str,
    parser_policy: str = STRICT_READER_POLICY,
) -> dict[str, object]:
    """Verify the complete S10 envelope before every materialization."""
    if not isinstance(expected_freeze_sha256, str) or len(expected_freeze_sha256) != 64:
        raise RawNewsError("freeze_expected_hash_invalid")
    try:
        actual_freeze_sha256 = sha256_file(freeze_manifest)
    except OSError as exc:
        raise RawNewsError("freeze_manifest_unreadable") from exc
    if actual_freeze_sha256.lower() != expected_freeze_sha256.lower():
        raise RawNewsError("freeze_manifest_hash_mismatch")
    try:
        envelope = json.loads(freeze_manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RawNewsError("freeze_manifest_unreadable") from exc
    if parser_policy not in (STRICT_READER_POLICY, FIELD_QUARANTINE_READER_POLICY):
        raise RawNewsError("reader_policy_invalid")
    if envelope.get("schema_version") != 1:
        raise RawNewsError("freeze_schema_version_invalid")
    if envelope.get("state_transition") != "S10_to_S20":
        raise RawNewsError("freeze_state_transition_invalid")
    if parser_policy == STRICT_READER_POLICY:
        if envelope.get("kind") != "complete_S10_scientific_freeze" or envelope.get("decision") != "D-052":
            raise RawNewsError("freeze_manifest_not_D052")
        if envelope.get("selected_content_opened_before_freeze") is not False:
            raise RawNewsError("freeze_content_preopened")
    else:
        if envelope.get("kind") != "complete_S10_scientific_freeze_amendment" or envelope.get("decision") != "D-054":
            raise RawNewsError("freeze_manifest_not_D054")
        if envelope.get("selected_content_opened_before_freeze") is not True:
            raise RawNewsError("amendment_content_disclosure_missing")
        if str(envelope.get("original_freeze_sha256", "")).lower() != ORIGINAL_FREEZE_SHA256:
            raise RawNewsError("amendment_original_freeze_mismatch")
        original_path = repo_root / ORIGINAL_FREEZE_RELATIVE
        try:
            if sha256_file(original_path).lower() != ORIGINAL_FREEZE_SHA256:
                raise RawNewsError("amendment_original_freeze_mismatch")
            original_envelope = json.loads(original_path.read_text(encoding="utf-8"))
        except RawNewsError:
            raise
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RawNewsError("amendment_original_freeze_unreadable") from exc
        if envelope.get("splits") != original_envelope.get("splits"):
            raise RawNewsError("amendment_split_grid_mismatch")
        if not isinstance(envelope.get("acquisition_manifest_sha256"), str) or len(envelope["acquisition_manifest_sha256"]) != 64:
            raise RawNewsError("amendment_acquisition_hash_missing")
    declared_policy = envelope.get(RAW_READER_POLICY_KEY, STRICT_READER_POLICY)
    if declared_policy != parser_policy:
        raise RawNewsError("freeze_reader_policy_mismatch")
    if envelope.get("gold_contestant_holdout_opened_before_freeze") is not False:
        raise RawNewsError("freeze_holdout_preopened")
    pins = envelope.get("pins")
    if not isinstance(pins, dict):
        raise RawNewsError("freeze_pins_missing")
    if not REQUIRED_SCIENTIFIC_PINS.issubset(pins):
        raise RawNewsError("freeze_scientific_pins_incomplete")
    if parser_policy == FIELD_QUARANTINE_READER_POLICY and not REQUIRED_AMENDMENT_PINS.issubset(pins):
        raise RawNewsError("amendment_pins_incomplete")
    for relative, expected in pins.items():
        path = (repo_root / relative).resolve()
        try:
            path.relative_to(repo_root.resolve())
        except ValueError as exc:
            raise RawNewsError("freeze_pin_outside_repo") from exc
        if not path.is_file() or not isinstance(expected, str):
            raise RawNewsError("freeze_pin_missing")
        if sha256_file(path).lower() != expected.lower():
            raise RawNewsError("freeze_pin_mismatch")
    split_rows = envelope.get("splits")
    if not isinstance(split_rows, list) or {row.get("split") for row in split_rows if isinstance(row, dict)} != set(SPLITS):
        raise RawNewsError("freeze_splits_invalid")
    for row in split_rows:
        selection = row.get("selection") if isinstance(row, dict) else None
        if not isinstance(selection, dict) or not isinstance(selection.get("date"), str):
            raise RawNewsError("freeze_selection_invalid")
        timestamps = selection.get("timestamps_utc")
        stamps = selection.get("stamps")
        expected_ticks = _expected_ticks(selection["date"])
        expected_stamps = [_stamp_from_timestamp(value) for value in expected_ticks]
        if timestamps != expected_ticks or stamps != expected_stamps or len(expected_ticks) != 40:
            raise RawNewsError("freeze_tick_grid_invalid")
    return {
        "freeze_manifest_sha256": actual_freeze_sha256,
        "pins": dict(pins),
        "decision": envelope["decision"],
        "parser_policy": parser_policy,
        "original_freeze_sha256": envelope.get("original_freeze_sha256", actual_freeze_sha256),
        "acquisition_manifest_sha256": envelope.get("acquisition_manifest_sha256"),
        "frozen_at": envelope.get("frozen_at"),
        "splits": split_rows,
    }


def archive_specs_from_freeze(
    freeze_manifest: Path,
    *,
    repo_root: Path,
    expected_freeze_sha256: str,
    parser_policy: str = STRICT_READER_POLICY,
    split: str | None = None,
) -> list[ArchiveSpec]:
    verified = verify_frozen_pins(
        repo_root, freeze_manifest, expected_freeze_sha256=expected_freeze_sha256, parser_policy=parser_policy
    )
    if split is not None and split not in SPLITS:
        raise RawNewsError("unknown_split")
    specs: list[ArchiveSpec] = []
    for row in verified["splits"]:
        if split is not None and row["split"] != split:
            continue
        for timestamp, stamp in zip(row["selection"]["timestamps_utc"], row["selection"]["stamps"]):
            specs.append(ArchiveSpec(row["split"], stamp, timestamp, GDELT_URL_TEMPLATE.format(stamp=stamp)))
    return specs


def validate_archive(path: Path, *, expected_member: str | None = None) -> tuple[str, str]:
    """Verify ZIP structure and CRC before any member bytes are parsed."""
    if not path.is_file():
        raise RawNewsError("archive_missing")
    try:
        with zipfile.ZipFile(path) as archive:
            members = [info for info in archive.infolist() if not info.is_dir()]
            if len(members) != 1:
                raise RawNewsError("archive_member_count")
            bad = archive.testzip()
            if bad is not None:
                raise RawNewsError("archive_crc_failure")
            member = members[0].filename
            if expected_member is not None and member != expected_member:
                raise RawNewsError("archive_member_mismatch")
    except zipfile.BadZipFile as exc:
        raise RawNewsError("archive_zip_invalid") from exc
    return member, sha256_file(path)


def download_archive(
    spec: ArchiveSpec,
    data_root: Path,
    *,
    freeze_manifest: Path | None = None,
    repo_root: Path | None = None,
    expected_freeze_sha256: str | None = None,
    timeout: int = 120,
) -> dict[str, object]:
    """Download one fixed archive once, atomically, then validate it."""
    if freeze_manifest is None or repo_root is None or expected_freeze_sha256 is None:
        raise RawNewsError("freeze_pin_verification_required")
    verify_frozen_pins(repo_root, freeze_manifest, expected_freeze_sha256=expected_freeze_sha256)
    destination = data_root / "archives" / spec.split / spec.filename
    partial = destination.with_name(destination.name + ".part")
    if destination.exists():
        member, archive_hash = validate_archive(destination, expected_member=f"{spec.stamp}.gkg.csv")
        return {"status": "reused", "split": spec.split, "stamp": spec.stamp, "sha256": archive_hash, "member": member, "bytes": destination.stat().st_size}
    if partial.exists():
        raise RawNewsError("partial_archive_present")
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(spec.url, headers={"User-Agent": "LabFlyBain-raw-news-v4/1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response, partial.open("xb") as handle:
            if getattr(response, "status", response.getcode()) != 200:
                raise RawNewsError("archive_http_status")
            while chunk := response.read(8 * 1024 * 1024):
                handle.write(chunk)
            handle.flush()
            os.fsync(handle.fileno())
        member, archive_hash = validate_archive(partial, expected_member=f"{spec.stamp}.gkg.csv")
        os.replace(partial, destination)
    except RawNewsError:
        raise
    except Exception as exc:
        raise RawNewsError("archive_download_failed") from exc
    finally:
        partial.unlink(missing_ok=True)
    return {"status": "downloaded", "split": spec.split, "stamp": spec.stamp, "sha256": archive_hash, "member": member, "bytes": destination.stat().st_size}


def acquire_fixed_archives(
    *,
    freeze_manifest: Path,
    repo_root: Path,
    data_root: Path,
    expected_freeze_sha256: str,
    split: str | None = None,
    timeout: int = 120,
) -> dict[str, object]:
    """Acquire only the frozen archive set, once each, with no fallback dates."""
    verified = verify_frozen_pins(repo_root, freeze_manifest, expected_freeze_sha256=expected_freeze_sha256)
    specs = archive_specs_from_freeze(
        freeze_manifest, repo_root=repo_root, expected_freeze_sha256=expected_freeze_sha256, split=split
    )
    manifest_root = data_root / ("sealed-holdout" if split == "holdout" else "acquisition")
    entries: list[dict[str, object]] = []
    try:
        for spec in specs:
            entries.append(download_archive(spec, data_root, freeze_manifest=freeze_manifest, repo_root=repo_root, expected_freeze_sha256=expected_freeze_sha256, timeout=timeout))
    except RawNewsError as exc:
        failed = {"schema_version": 1, "status": "failed", "error_code": exc.code, "freeze_manifest_sha256": verified["freeze_manifest_sha256"], "requested_archive_count": len(specs), "completed_archive_count": len(entries)}
        _atomic_write(manifest_root / "manifest.failed.json", canonical_json_bytes(failed))
        raise
    manifest = {
        "schema_version": 1,
        "status": "completed",
        "freeze_manifest_sha256": verified["freeze_manifest_sha256"],
        "split": split,
        "archive_count": len(entries),
        "archives": entries,
    }
    _atomic_write(manifest_root / "manifest.json", canonical_json_bytes(manifest))
    return manifest


def _permitted_fingerprint(record: Mapping[str, object]) -> str:
    payload = {key: record[key] for key in ("source", "title", "url", "text")}
    return sha256_bytes(canonical_json_bytes(payload))


def _parse_member(path: Path, spec: ArchiveSpec) -> list[ParsedRow]:
    return _parse_member_with_integrity(path, spec, integrity_seen={})


def _parse_member_with_integrity(
    path: Path,
    spec: ArchiveSpec,
    *,
    integrity_seen: dict[str, str],
) -> list[ParsedRow]:
    member, archive_hash = validate_archive(path, expected_member=f"{spec.stamp}.gkg.csv")
    rows: list[ParsedRow] = []
    try:
        with zipfile.ZipFile(path) as archive, archive.open(member) as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8", errors="strict", newline="")
            reader = csv.reader(text, delimiter="\t", quoting=csv.QUOTE_NONE, strict=True)
            for row_number, row in enumerate(reader, start=1):
                if len(row) < 27:
                    raise RawNewsError("malformed_tsv_row")
                provider_id = _ascii_strip(row[0])
                if not provider_id:
                    raise RawNewsError("provider_id_empty")
                source_raw, url_raw, extras_raw = row[3], row[4], row[26]
                source = _ascii_strip(source_raw)
                url = _ascii_strip(url_raw)
                title = parse_page_title(extras_raw)
                permitted_payload = {
                    "source": source,
                    "title": title,
                    "url": url,
                    "text": None,
                }
                permitted_fingerprint = sha256_bytes(canonical_json_bytes(permitted_payload))
                previous_fingerprint = integrity_seen.get(provider_id)
                if previous_fingerprint is not None and previous_fingerprint != permitted_fingerprint:
                    raise RawNewsError("conflicting_provider_payload")
                integrity_seen.setdefault(provider_id, permitted_fingerprint)
                if not any(safe_surface_hit(title, url, ticker) for ticker in FROZEN_TICKERS):
                    continue
                record = {
                    "record_id": hashlib.sha256(b"gdelt-gkg-v2\0" + provider_id.encode("utf-8")).hexdigest(),
                    "observed_at_utc": spec.observed_at_utc,
                    "source": source,
                    "title": title,
                    "url": url,
                    "text": None,
                }
                rows.append(
                    ParsedRow(
                        provider_id,
                        record,
                        permitted_fingerprint,
                        spec.observed_at_utc,
                        archive_hash,
                        member,
                        row_number,
                        {
                            "provider_id_raw": row[0],
                            "source_raw": source_raw,
                            "url_raw": url_raw,
                            "extras_raw": extras_raw,
                        },
                    )
                )
    except UnicodeDecodeError as exc:
        raise RawNewsError("archive_utf8_invalid") from exc
    except csv.Error as exc:
        raise RawNewsError("malformed_tsv") from exc
    return rows


def _parse_member_field_quarantine(
    path: Path,
    spec: ArchiveSpec,
    *,
    integrity_seen: dict[str, str],
    quarantine: list[dict[str, object]],
) -> list[ParsedRow]:
    """Read only required fields as UTF-8; quarantine bad physical rows."""
    member, archive_hash = validate_archive(path, expected_member=f"{spec.stamp}.gkg.csv")
    rows: list[ParsedRow] = []
    title_pattern = re.compile(br"<PAGE_TITLE>(.*?)</PAGE_TITLE>", re.IGNORECASE | re.DOTALL)

    def quarantine_row(row_number: int, line: bytes, reason: str) -> None:
        quarantine.append(
            {
                "archive_sha256": archive_hash,
                "member": member,
                "row_number": row_number,
                "line_sha256": sha256_bytes(line),
                "reason": reason,
            }
        )

    with zipfile.ZipFile(path) as archive, archive.open(member) as source:
        for row_number, line in enumerate(source, start=1):
            try:
                cells = line.rstrip(b"\r\n").split(b"\t")
                if len(cells) < 27:
                    raise ValueError("malformed_structure")
                provider_id_raw = cells[0].decode("utf-8", "strict")
                provider_id = _ascii_strip(provider_id_raw)
                if not provider_id:
                    raise ValueError("empty_provider_id")
                source_raw = cells[3].decode("utf-8", "strict")
                url_raw = cells[4].decode("utf-8", "strict")
                source_value = _ascii_strip(source_raw)
                url_value = _ascii_strip(url_raw)
                title_match = title_pattern.search(cells[26])
                if title_match is None:
                    title_value = ""
                else:
                    title_raw = title_match.group(1).decode("utf-8", "strict")
                    title_value = parse_page_title(f"<PAGE_TITLE>{title_raw}</PAGE_TITLE>")
            except UnicodeDecodeError:
                quarantine_row(row_number, line, "invalid_required_utf8")
                continue
            except ValueError as exc:
                quarantine_row(row_number, line, str(exc))
                continue

            permitted_payload = {
                "source": source_value,
                "title": title_value,
                "url": url_value,
                "text": None,
            }
            permitted_fingerprint = sha256_bytes(canonical_json_bytes(permitted_payload))
            previous_fingerprint = integrity_seen.get(provider_id)
            if previous_fingerprint is not None and previous_fingerprint != permitted_fingerprint:
                raise RawNewsError("conflicting_provider_payload")
            integrity_seen.setdefault(provider_id, permitted_fingerprint)
            if not any(safe_surface_hit(title_value, url_value, ticker) for ticker in FROZEN_TICKERS):
                continue
            rows.append(
                ParsedRow(
                    provider_id,
                    {
                        "record_id": hashlib.sha256(b"gdelt-gkg-v2\0" + provider_id.encode("utf-8")).hexdigest(),
                        "observed_at_utc": spec.observed_at_utc,
                        "source": source_value,
                        "title": title_value,
                        "url": url_value,
                        "text": None,
                    },
                    permitted_fingerprint,
                    spec.observed_at_utc,
                    archive_hash,
                    member,
                    row_number,
                    {
                        "provider_id_raw": provider_id_raw,
                        "source_raw": source_raw,
                        "url_raw": url_raw,
                    },
                    base64.b64encode(line).decode("ascii"),
                )
            )
    return rows


def parse_archive(path: Path, spec: ArchiveSpec) -> list[dict[str, object]]:
    """Parse one validated archive into contestant-shaped records only."""
    return [row.record for row in _parse_member(path, spec)]


def _deduplicate(rows: Iterable[ParsedRow]) -> list[ParsedRow]:
    chosen: dict[str, ParsedRow] = {}
    for row in rows:
        previous = chosen.get(row.provider_id)
        if previous is None:
            chosen[row.provider_id] = row
            continue
        if previous.permitted_fingerprint != row.permitted_fingerprint:
            raise RawNewsError("conflicting_provider_payload")
        previous_key = (previous.observed_at_utc, previous.archive_sha256, previous.row_number)
        current_key = (row.observed_at_utc, row.archive_sha256, row.row_number)
        if current_key < previous_key:
            chosen[row.provider_id] = row
    return sorted(chosen.values(), key=lambda row: (row.observed_at_utc, row.record["record_id"]))


def _chunk_tick(records: list[dict[str, object]], tick: str, max_bytes: int) -> list[bytes]:
    if not records:
        records_bytes = canonical_json_bytes([])
        if len(records_bytes) > max_bytes:
            raise RawNewsError("empty_chunk_overflow")
        return [canonical_json_bytes({"final_chunk": True, "observed_at_utc": tick, "records": [], "tick_id": tick})]
    chunks: list[list[dict[str, object]]] = []
    current: list[dict[str, object]] = []
    for record in records:
        candidate = current + [record]
        encoded = canonical_json_bytes(candidate)
        if len(encoded) <= max_bytes:
            current = candidate
            continue
        if not current:
            raise RawNewsError("singleton_record_overflow")
        chunks.append(current)
        current = [record]
        singleton = canonical_json_bytes(current)
        if len(singleton) > max_bytes:
            raise RawNewsError("singleton_record_overflow")
    chunks.append(current)
    return [
        canonical_json_bytes({
            "final_chunk": index == len(chunks) - 1,
            "observed_at_utc": tick,
            "records": chunk,
            "tick_id": tick,
        })
        for index, chunk in enumerate(chunks)
    ]


def _load_acquisition_manifest(
    path: Path,
    *,
    split: str,
    specs: Iterable[ArchiveSpec],
    expected_freeze_sha256: str,
    expected_manifest_sha256: str | None = None,
) -> dict[str, Mapping[str, object]]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RawNewsError("acquisition_manifest_unreadable") from exc
    if expected_manifest_sha256 is not None and sha256_file(path).lower() != expected_manifest_sha256.lower():
        raise RawNewsError("acquisition_manifest_hash_mismatch")
    if payload.get("schema_version") != 1 or payload.get("status") != "completed":
        raise RawNewsError("acquisition_manifest_invalid")
    if str(payload.get("freeze_manifest_sha256", "")).lower() != expected_freeze_sha256.lower():
        raise RawNewsError("acquisition_freeze_hash_mismatch")
    rows = payload.get("archives")
    if not isinstance(rows, list):
        raise RawNewsError("acquisition_archives_missing")
    entries: dict[str, Mapping[str, object]] = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("split") != split or not isinstance(row.get("stamp"), str):
            continue
        stamp = row["stamp"]
        if stamp in entries:
            raise RawNewsError("acquisition_archive_duplicate")
        if row.get("member") != f"{stamp}.gkg.csv":
            raise RawNewsError("acquisition_member_mismatch")
        if not isinstance(row.get("sha256"), str) or len(row["sha256"]) != 64:
            raise RawNewsError("acquisition_hash_missing")
        entries[stamp] = row
    expected_stamps = {spec.stamp for spec in specs}
    if set(entries) != expected_stamps:
        raise RawNewsError("acquisition_archive_set_mismatch")
    return entries


def materialize_split(
    *,
    split: str,
    archive_paths: Mapping[str, Path],
    freeze_manifest: Path,
    repo_root: Path,
    data_root: Path,
    expected_freeze_sha256: str,
    parser_policy: str = STRICT_READER_POLICY,
    acquisition_manifest: Path | None = None,
    max_chunk_bytes: int = MAX_CHUNK_BYTES,
) -> dict[str, object]:
    """Parse and write one split; no completed manifest is emitted on failure."""
    if split not in SPLITS:
        raise RawNewsError("unknown_split")
    verified = verify_frozen_pins(
        repo_root, freeze_manifest, expected_freeze_sha256=expected_freeze_sha256, parser_policy=parser_policy
    )
    specs = archive_specs_from_freeze(
        freeze_manifest,
        repo_root=repo_root,
        expected_freeze_sha256=expected_freeze_sha256,
        parser_policy=parser_policy,
        split=split,
    )
    split_rows = [row for row in verified["splits"] if row["split"] == split]
    ticks = split_rows[0]["selection"]["timestamps_utc"]
    try:
        manifest_path = acquisition_manifest or data_root / "acquisition" / "manifest.json"
        acquisition_entries = _load_acquisition_manifest(
            manifest_path,
            split=split,
            specs=specs,
            expected_freeze_sha256=str(verified.get("original_freeze_sha256", expected_freeze_sha256)),
            expected_manifest_sha256=verified.get("acquisition_manifest_sha256"),
        )
        parsed: list[ParsedRow] = []
        integrity_seen: dict[str, str] = {}
        archive_meta: list[dict[str, object]] = []
        quarantine: list[dict[str, object]] = []
        for spec in specs:
            path = archive_paths.get(spec.stamp)
            if path is None:
                raise RawNewsError("archive_missing_from_mapping")
            member, archive_hash = validate_archive(path, expected_member=f"{spec.stamp}.gkg.csv")
            expected_archive = acquisition_entries.get(spec.stamp)
            if expected_archive is None or str(expected_archive.get("sha256", "")).lower() != archive_hash.lower():
                raise RawNewsError("archive_hash_mismatch")
            archive_meta.append({"stamp": spec.stamp, "sha256": archive_hash, "member": member, "bytes": path.stat().st_size})
            if parser_policy == FIELD_QUARANTINE_READER_POLICY:
                parsed.extend(
                    _parse_member_field_quarantine(
                        path, spec, integrity_seen=integrity_seen, quarantine=quarantine
                    )
                )
            else:
                parsed.extend(_parse_member_with_integrity(path, spec, integrity_seen=integrity_seen))
        retained = _deduplicate(parsed)
        by_tick: dict[str, list[dict[str, object]]] = {tick: [] for tick in ticks}
        provenance_rows = parsed if parser_policy == FIELD_QUARANTINE_READER_POLICY else retained
        for row in provenance_rows:
            if row.observed_at_utc not in by_tick:
                raise RawNewsError("record_tick_outside_freeze")
            by_tick[row.observed_at_utc].append(row.record)
        for values in by_tick.values():
            values.sort(key=lambda record: (record["observed_at_utc"], record["record_id"]))
        private_root = data_root / ("sealed-holdout" if split == "holdout" else split)
        chunks_payload: list[bytes] = []
        provenance_payload: list[bytes] = []
        tick_stats: list[dict[str, object]] = []
        for tick in ticks:
            encoded_chunks = _chunk_tick(by_tick[tick], tick, max_chunk_bytes)
            chunks_payload.extend(encoded_chunks)
            tick_stats.append({"tick_end_utc": tick, "record_count": len(by_tick[tick]), "chunk_count": len(encoded_chunks), "chunk_sha256": [sha256_bytes(item) for item in encoded_chunks]})
        for row in retained:
            provenance_entry: dict[str, object] = {
                "archive_sha256": row.archive_sha256,
                "member": row.member,
                "row_number": row.row_number,
                "provider_id": row.provider_id,
                "original_fields": row.original_fields,
            }
            if row.original_line_base64 is not None:
                provenance_entry["original_line_base64"] = row.original_line_base64
            provenance_payload.append(canonical_json_bytes(provenance_entry))
        chunks_bytes = b"".join(chunks_payload)
        provenance_bytes = b"".join(provenance_payload)
        quarantine_bytes = b"".join(canonical_json_bytes(item) for item in quarantine)
        _atomic_write(private_root / "feed.jsonl", chunks_bytes)
        _atomic_write(private_root / "provenance.jsonl", provenance_bytes)
        if parser_policy == FIELD_QUARANTINE_READER_POLICY:
            _atomic_write(private_root / "quarantine.jsonl", quarantine_bytes)
        archive_meta_bytes = canonical_json_bytes(archive_meta)
        _atomic_write(private_root / "archive_meta.json", archive_meta_bytes)
        manifest = {
            "schema_version": 1,
            "status": "completed",
            "split": split,
            "freeze_manifest_sha256": verified["freeze_manifest_sha256"],
            "gdelt_probe_sha256": verified["pins"]["src/labflybain/gdelt_probe.py"],
            "required_tick_count": 40,
            "retained_record_count": len(retained),
            "admitted_record_count_before_dedup": len(parsed),
            "duplicate_provider_rows_removed": len(parsed) - len(retained),
            "archive_count": len(archive_meta),
            "archives_sha256": sha256_bytes(canonical_json_bytes(archive_meta)),
            "archive_meta_sha256": sha256_bytes(archive_meta_bytes),
            "feed_sha256": sha256_bytes(chunks_bytes),
            "provenance_sha256": sha256_bytes(provenance_bytes),
            "provenance_record_count": len(provenance_rows),
            "ticks": tick_stats,
            "holdout_private": split == "holdout",
            "parser_policy": parser_policy,
            "quarantine_count": len(quarantine),
            "quarantine_sha256": sha256_bytes(quarantine_bytes) if parser_policy == FIELD_QUARANTINE_READER_POLICY else None,
        }
        manifest_bytes = canonical_json_bytes(manifest)
        _atomic_write(private_root / "manifest.json", manifest_bytes)
        return manifest
    except RawNewsError as exc:
        failed_root = data_root / ("sealed-holdout" if split == "holdout" else split)
        failed = {
            "schema_version": 1,
            "status": "failed",
            "split": split,
            "error_code": exc.code,
            "freeze_manifest_sha256": verified["freeze_manifest_sha256"],
        }
        _atomic_write(failed_root / "manifest.failed.json", canonical_json_bytes(failed))
        raise


def materialize_all(
    *,
    archive_paths_by_split: Mapping[str, Mapping[str, Path]],
    freeze_manifest: Path,
    repo_root: Path,
    data_root: Path,
    expected_freeze_sha256: str,
    parser_policy: str = STRICT_READER_POLICY,
    acquisition_manifest: Path | None = None,
    max_chunk_bytes: int = MAX_CHUNK_BYTES,
) -> dict[str, object]:
    """Materialize all fixed splits and emit only a completed aggregate if all pass."""
    verified = verify_frozen_pins(
        repo_root, freeze_manifest, expected_freeze_sha256=expected_freeze_sha256, parser_policy=parser_policy
    )
    results: dict[str, object] = {}
    try:
        for split in SPLITS:
            results[split] = materialize_split(
                split=split,
                archive_paths=archive_paths_by_split[split],
                freeze_manifest=freeze_manifest,
                repo_root=repo_root,
                data_root=data_root,
                expected_freeze_sha256=expected_freeze_sha256,
                parser_policy=parser_policy,
                acquisition_manifest=acquisition_manifest,
                max_chunk_bytes=max_chunk_bytes,
            )
    except (KeyError, RawNewsError) as exc:
        failed = {"schema_version": 1, "status": "failed", "error_code": getattr(exc, "code", "split_failed"), "freeze_manifest_sha256": verified["freeze_manifest_sha256"]}
        _atomic_write(data_root / "manifest.failed.json", canonical_json_bytes(failed))
        raise
    aggregate = {"schema_version": 1, "status": "completed", "freeze_manifest_sha256": verified["freeze_manifest_sha256"], "splits": {name: results[name] for name in SPLITS}}
    _atomic_write(data_root / "manifest.json", canonical_json_bytes(aggregate))
    return aggregate


def _build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LabFlyBain v4 fixed raw-news transport")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("acquire", "materialize"):
        command = sub.add_parser(name)
        command.add_argument("--repo-root", type=Path, required=True)
        command.add_argument("--freeze", type=Path, required=True)
        command.add_argument("--data-root", type=Path, required=True)
        command.add_argument("--expected-freeze-sha256", required=True)
        command.add_argument("--parser-policy", choices=(STRICT_READER_POLICY, FIELD_QUARANTINE_READER_POLICY), default=STRICT_READER_POLICY)
        command.add_argument("--acquisition-manifest", type=Path)
        command.add_argument("--split", choices=SPLITS)
        command.add_argument("--timeout", type=int, default=120)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_cli().parse_args(argv)
    try:
        if args.command == "acquire":
            result = acquire_fixed_archives(
                freeze_manifest=args.freeze,
                repo_root=args.repo_root,
                data_root=args.data_root,
                expected_freeze_sha256=args.expected_freeze_sha256,
                split=args.split,
                timeout=args.timeout,
            )
            print(json.dumps({"status": result["status"], "split": result["split"], "archive_count": result["archive_count"]}, sort_keys=True))
            return 0
        specs = archive_specs_from_freeze(
            args.freeze,
            repo_root=args.repo_root,
            expected_freeze_sha256=args.expected_freeze_sha256,
            parser_policy=args.parser_policy,
            split=args.split,
        )
        selected = [args.split] if args.split else list(SPLITS)
        mappings = {
            split: {
                spec.stamp: args.data_root / "archives" / split / spec.filename
                for spec in specs if spec.split == split
            }
            for split in selected
        }
        result = materialize_split(
            split=selected[0], archive_paths=mappings[selected[0]], freeze_manifest=args.freeze,
            repo_root=args.repo_root, data_root=args.data_root, expected_freeze_sha256=args.expected_freeze_sha256,
            parser_policy=args.parser_policy,
            acquisition_manifest=args.acquisition_manifest,
        ) if args.split else materialize_all(
            archive_paths_by_split=mappings, freeze_manifest=args.freeze,
            repo_root=args.repo_root,
            data_root=args.data_root,
            expected_freeze_sha256=args.expected_freeze_sha256,
            parser_policy=args.parser_policy,
            acquisition_manifest=args.acquisition_manifest,
        )
        print(json.dumps({"status": result["status"], "split": result.get("split"), "archive_count": result.get("archive_count")}, sort_keys=True))
        return 0
    except RawNewsError as exc:
        print(json.dumps({"status": "failed", "error_code": exc.code}, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
