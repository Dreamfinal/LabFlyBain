from __future__ import annotations

import gzip
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .common import sha256_file, write_json_atomic
from .events import (
    FilingEvent,
    MergedEvent,
    is_qualifying_8k,
    parse_acceptance_datetime_header,
    parse_items,
    parse_sec_json_datetime,
)
from .universe import normalize_cik


EMAIL_RE = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")
DEFAULT_RATE = 8.0


@dataclass(frozen=True)
class SecSourceRecord:
    url: str
    local_path: str
    byte_size: int
    sha256: str


class SecClient:
    def __init__(
        self,
        user_agent: str | None = None,
        *,
        max_requests_per_second: float = DEFAULT_RATE,
        timeout: int = 60,
    ) -> None:
        self.user_agent = user_agent or os.environ.get("SEC_USER_AGENT", "")
        if not self.user_agent or not EMAIL_RE.search(self.user_agent):
            raise ValueError(
                "SEC_USER_AGENT must identify the requester and include a contact email, "
                "for example 'Organization Name contact@example.com'."
            )
        if max_requests_per_second <= 0 or max_requests_per_second > 10:
            raise ValueError("SEC request rate must be >0 and <=10 requests/second")
        self.minimum_interval = 1.0 / max_requests_per_second
        self.timeout = timeout
        self._last_request = 0.0

    def _throttle(self) -> None:
        elapsed = time.monotonic() - self._last_request
        if elapsed < self.minimum_interval:
            time.sleep(self.minimum_interval - elapsed)

    def get_bytes(self, url: str, retries: int = 5) -> bytes:
        last_error: Exception | None = None
        for attempt in range(retries):
            self._throttle()
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": self.user_agent,
                    "Accept-Encoding": "gzip",
                },
            )
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    self._last_request = time.monotonic()
                    payload = response.read()
                    if response.headers.get("Content-Encoding", "").lower() == "gzip":
                        payload = gzip.decompress(payload)
                    return payload
            except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
                self._last_request = time.monotonic()
                last_error = exc
                retryable = not isinstance(exc, urllib.error.HTTPError) or exc.code in {
                    429, 500, 502, 503, 504
                }
                if not retryable or attempt + 1 == retries:
                    raise
                time.sleep(min(2**attempt, 16))
        raise RuntimeError(f"SEC request failed: {last_error}")

    def get_json(self, url: str) -> dict[str, Any]:
        return json.loads(self.get_bytes(url).decode("utf-8"))

    def download(self, url: str, path: Path, *, reuse_existing: bool = True) -> SecSourceRecord:
        path.parent.mkdir(parents=True, exist_ok=True)
        if reuse_existing and path.exists():
            return SecSourceRecord(
                url=url,
                local_path=str(path),
                byte_size=path.stat().st_size,
                sha256=sha256_file(path),
            )
        payload = self.get_bytes(url)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_bytes(payload)
        os.replace(temporary, path)
        return SecSourceRecord(
            url=url,
            local_path=str(path),
            byte_size=len(payload),
            sha256=sha256_file(path),
        )


def is_operating_submission(
    payload: dict[str, Any], required_entity_type: str = "operating"
) -> bool:
    entity_type = str(payload.get("entityType") or "").strip().lower()
    return entity_type == required_entity_type.strip().lower()


def is_operating_submission(
    payload: dict[str, Any], required_entity_type: str = "operating"
) -> bool:
    entity_type = str(payload.get("entityType") or "").strip().lower()
    return entity_type == required_entity_type.strip().lower()


def is_operating_submission(
    payload: dict[str, Any], required_entity_type: str = "operating"
) -> bool:
    entity_type = str(payload.get("entityType") or "").strip().lower()
    return entity_type == required_entity_type.strip().lower()


def _flatten_submission_payload(payload: dict[str, Any]) -> list[dict[str, Any]]:
    filings = payload.get("filings")
    recent = filings.get("recent") if isinstance(filings, dict) else None
    source = recent if isinstance(recent, dict) else payload
    array_keys = [key for key, value in source.items() if isinstance(value, list)]
    if not array_keys:
        return []
    length = max(len(source[key]) for key in array_keys)
    records: list[dict[str, Any]] = []
    for idx in range(length):
        record: dict[str, Any] = {}
        for key in array_keys:
            values = source[key]
            record[key] = values[idx] if idx < len(values) else None
        records.append(record)
    return records


def fetch_primary_submission(
    client: SecClient,
    cik: str,
    raw_dir: Path,
    *,
    submissions_template: str,
) -> tuple[dict[str, Any], SecSourceRecord]:
    cik10 = normalize_cik(cik)
    url = submissions_template.format(cik10=cik10)
    primary_path = raw_dir / f"CIK{cik10}.json"
    source = client.download(url, primary_path)
    primary = json.loads(primary_path.read_text(encoding="utf-8"))
    return primary, source


def fetch_submission_records_from_primary(
    client: SecClient,
    primary: dict[str, Any],
    raw_dir: Path,
    *,
    historical_template: str,
) -> tuple[list[dict[str, Any]], list[SecSourceRecord]]:
    records = _flatten_submission_payload(primary)
    sources: list[SecSourceRecord] = []
    for item in primary.get("filings", {}).get("files", []) or []:
        filename = item.get("name")
        if not filename:
            continue
        hist_url = historical_template.format(filename=filename)
        hist_path = raw_dir / filename
        sources.append(client.download(hist_url, hist_path))
        records.extend(
            _flatten_submission_payload(json.loads(hist_path.read_text(encoding="utf-8")))
        )
    return records, sources


def fetch_all_submission_records(
    client: SecClient,
    cik: str,
    raw_dir: Path,
    *,
    submissions_template: str,
    historical_template: str,
) -> tuple[list[dict[str, Any]], list[SecSourceRecord]]:
    primary, primary_source = fetch_primary_submission(
        client, cik, raw_dir, submissions_template=submissions_template
    )
    records, historical_sources = fetch_submission_records_from_primary(
        client, primary, raw_dir, historical_template=historical_template
    )
    return records, [primary_source, *historical_sources]


def qualifying_filings_from_records(
    cik: str,
    records: Iterable[dict[str, Any]],
    qualifying_items: set[str],
    *,
    start_utc: datetime,
    end_utc: datetime,
) -> list[FilingEvent]:
    result: list[FilingEvent] = []
    for record in records:
        form = str(record.get("form") or "")
        items = parse_items(record.get("items"))
        if not is_qualifying_8k(form, items, qualifying_items):
            continue
        acceptance = record.get("acceptanceDateTime")
        accession = str(record.get("accessionNumber") or "").strip()
        if not acceptance or not accession:
            continue
        accepted = parse_sec_json_datetime(str(acceptance))
        if start_utc <= accepted < end_utc:
            result.append(
                FilingEvent(
                    accepted_utc=accepted,
                    cik=normalize_cik(cik),
                    accession=accession,
                    items=items,
                )
            )
    return sorted(result)


def qualifying_current_reports_from_records(
    cik: str,
    records: Iterable[dict[str, Any]],
    *,
    target_form: str,
    qualifying_8k_items: set[str],
    start_utc: datetime,
    end_utc: datetime,
) -> list[FilingEvent]:
    """Return frozen POC-v2 current-report targets without changing v1 behavior."""
    normalized_form = target_form.strip().upper()
    if normalized_form not in {"8-K", "6-K"}:
        raise ValueError(f"unsupported POC current-report form: {target_form}")

    result: list[FilingEvent] = []
    for record in records:
        form = str(record.get("form") or "").strip().upper()
        items = parse_items(record.get("items"))
        if normalized_form == "8-K":
            if not is_qualifying_8k(form, items, qualifying_8k_items):
                continue
        elif form != "6-K":
            continue

        acceptance = record.get("acceptanceDateTime")
        accession = str(record.get("accessionNumber") or "").strip()
        if not acceptance or not accession:
            continue
        accepted = parse_sec_json_datetime(str(acceptance))
        if start_utc <= accepted < end_utc:
            result.append(
                FilingEvent(
                    accepted_utc=accepted,
                    cik=normalize_cik(cik),
                    accession=accession,
                    items=items if normalized_form == "8-K" else (),
                )
            )
    return sorted(result)


def verify_acceptance_headers(
    client: SecClient,
    filings: list[FilingEvent],
    raw_dir: Path,
    *,
    submission_text_template: str,
) -> tuple[list[FilingEvent], list[SecSourceRecord]]:
    verified: list[FilingEvent] = []
    sources: list[SecSourceRecord] = []
    for filing in filings:
        cik_int = str(int(filing.cik))
        nodash = filing.accession.replace("-", "")
        url = submission_text_template.format(
            cik_int=cik_int, accession_nodash=nodash, accession=filing.accession
        )
        path = raw_dir / cik_int / nodash / f"{filing.accession}.txt"
        source = client.download(url, path)
        sources.append(source)
        text = path.read_text(encoding="latin-1", errors="replace")
        header_time = parse_acceptance_datetime_header(text)
        if abs((header_time - filing.accepted_utc).total_seconds()) > 1:
            raise ValueError(
                f"SEC acceptance mismatch for {filing.accession}: "
                f"header={header_time.isoformat()} submissions={filing.accepted_utc.isoformat()}"
            )
        verified.append(
            FilingEvent(
                accepted_utc=header_time,
                cik=filing.cik,
                accession=filing.accession,
                items=filing.items,
            )
        )
    return verified, sources


def merged_event_rows(events: list[MergedEvent]) -> list[dict[str, Any]]:
    return [
        {
            "cik": event.cik,
            "t0_utc": event.t0_utc.astimezone(timezone.utc).isoformat(),
            "accessions": list(event.accessions),
            "items": list(event.items),
        }
        for event in events
    ]


def write_sec_source_manifest(path: Path, sources: list[SecSourceRecord]) -> None:
    write_json_atomic(path, {"schema_version": 1, "sources": [asdict(item) for item in sources]})
