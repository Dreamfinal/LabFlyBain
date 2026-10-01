from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import heapq
import html
import io
import json
import math
import re
import statistics
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

from .common import sha256_file, write_json_atomic

REPRESENTATIVE_DAYS = ("20180102", "20210615", "20230615")
ANCHOR_HOURS = tuple(range(0, 24, 3))
ANCHOR_MINUTES = (0, 15, 30, 45)
GDELT_BASE_URL = "https://data.gdeltproject.org/gdeltv2"
USER_AGENT = "LabFlyBain-instrumentation-probe/1.0"
CSV_FIELD_LIMIT = 16 * 1024 * 1024
csv.field_size_limit(CSV_FIELD_LIMIT)

ISSUERS: dict[str, dict[str, object]] = {
    "INTC": {"cik": "0000050863", "legal_name": "INTEL CORP", "legal": ["intel corp", "intel corporation"], "brand": ["intel"]},
    "GILD": {"cik": "0000882095", "legal_name": "GILEAD SCIENCES, INC.", "legal": ["gilead sciences", "gilead sciences inc"], "brand": ["gilead"]},
    "GOOG": {"cik": "0001652044", "legal_name": "Alphabet Inc.", "legal": ["alphabet", "alphabet inc"], "brand": ["google"]},
    "BABA": {"cik": "0001577552", "legal_name": "Alibaba Group Holding Ltd", "legal": ["alibaba group holding", "alibaba group holding ltd"], "brand": ["alibaba", "alibaba group"]},
    "BA": {"cik": "0000012927", "legal_name": "BOEING CO", "legal": ["boeing co", "the boeing company"], "brand": ["boeing"]},
    "DIS": {"cik": "0001744489", "legal_name": "Walt Disney Co", "legal": ["walt disney", "walt disney co", "the walt disney company"], "brand": ["disney"]},
    "T": {"cik": "0000732717", "legal_name": "AT&T INC.", "legal": ["at&t inc"], "brand": ["at&t"]},
    "WMT": {"cik": "0000104169", "legal_name": "Walmart Inc.", "legal": ["walmart inc"], "brand": ["walmart"]},
    "FDX": {"cik": "0001048911", "legal_name": "FEDEX CORP", "legal": ["fedex corp", "fedex corporation"], "brand": ["fedex"]},
    "MU": {"cik": "0000723125", "legal_name": "MICRON TECHNOLOGY INC", "legal": ["micron technology", "micron technology inc"], "brand": ["micron"]},
}


def normalize(value: str) -> str:
    value = html.unescape(value or "").casefold().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def parse_gkg_organizations(raw: str) -> list[str]:
    names: list[str] = []
    for item in (raw or "").split(";"):
        if not item:
            continue
        name = item.rsplit(",", 1)[0].strip()
        if name:
            names.append(name)
    return names


def parse_page_title(extras: str) -> str:
    match = re.search(r"<PAGE_TITLE>(.*?)</PAGE_TITLE>", extras or "", re.I | re.S)
    if not match:
        return ""
    return re.sub(r"\s+", " ", html.unescape(match.group(1))).strip()


def _contains_alias(text_normalized: str, aliases: Iterable[str]) -> bool:
    return any(
        re.search(
            r"(?<![a-z0-9])" + re.escape(normalize(alias)) + r"(?![a-z0-9])",
            text_normalized,
        )
        for alias in aliases
    )


ORG_ALIASES = {
    ticker: {normalize(alias) for alias in meta["legal"] + meta["brand"]}
    for ticker, meta in ISSUERS.items()
}
SURFACE_ALIASES = {
    ticker: list(meta["legal"] + meta["brand"])
    for ticker, meta in ISSUERS.items()
}


def safe_surface_hit(title: str, url: str, ticker: str) -> bool:
    title_raw = html.unescape(title or "")
    title_normalized = normalize(title_raw)
    path_normalized = normalize(urllib.parse.unquote(urllib.parse.urlsplit(url or "").path))

    if ticker == "INTC":
        return (
            bool(re.search(r"(?<![A-Za-z])Intel(?![A-Za-z])", title_raw))
            or _contains_alias(title_normalized, ("intel corp", "intel corporation"))
            or _contains_alias(path_normalized, ("intel corp", "intel corporation"))
        )

    if ticker == "T":
        return (
            bool(
                re.search(
                    r"(?i)(?<![A-Za-z0-9])AT&T(?:\s+Inc\.?)?(?![A-Za-z0-9])",
                    title_raw,
                )
            )
            or _contains_alias(path_normalized, ("att inc",))
        )

    if ticker == "MU":
        if _contains_alias(title_normalized, ("micron technology", "micron technology inc")):
            return True
        if (
            re.search(r"(?i)(?<![A-Za-z0-9])Micron(?![A-Za-z0-9])", title_raw)
            and not re.search(r"(?i)Micron\s+Ventures", title_raw)
        ):
            return True
        return _contains_alias(path_normalized, ("micron technology", "micron technology inc"))

    return _contains_alias(
        normalize(title_raw + " " + path_normalized),
        SURFACE_ALIASES[ticker],
    )


def association_hits(org_names: Iterable[str], title: str, url: str) -> tuple[set[str], set[str]]:
    org_norms = {normalize(name) for name in org_names}
    org_hits: set[str] = set()
    surface_hits: set[str] = set()
    for ticker in ISSUERS:
        if org_norms & ORG_ALIASES[ticker]:
            org_hits.add(ticker)
        if safe_surface_hit(title, url, ticker):
            surface_hits.add(ticker)
    return org_hits, surface_hits


def requested_stamps(
    days: Iterable[str] = REPRESENTATIVE_DAYS,
    anchor_hours: Iterable[int] = ANCHOR_HOURS,
    anchor_minutes: Iterable[int] = ANCHOR_MINUTES,
) -> list[str]:
    stamps: list[str] = []
    for day in days:
        for hour in anchor_hours:
            for minute in anchor_minutes:
                stamps.append(f"{day}{hour:02d}{minute:02d}00")
    return stamps


def fetch_gkg(cache_dir: Path, stamp: str, *, timeout: int = 60) -> tuple[Path | None, str]:
    path = cache_dir / f"{stamp}.gkg.csv.zip"
    if path.exists():
        return path, "available"

    url = f"{GDELT_BASE_URL}/{stamp}.gkg.csv.zip"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    partial = path.with_suffix(path.suffix + ".part")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response, partial.open("wb") as handle:
            while chunk := response.read(1 << 20):
                handle.write(chunk)
    except urllib.error.HTTPError as exc:
        partial.unlink(missing_ok=True)
        if exc.code == 404:
            return None, "missing_http_404"
        raise

    partial.replace(path)
    return path, "available"


def iter_gkg_rows(path: Path, stamp: str):
    with zipfile.ZipFile(path) as archive:
        member = archive.namelist()[0]
        with archive.open(member) as raw:
            stream = io.TextIOWrapper(raw, encoding="utf-8", errors="replace")
            for row in csv.reader(stream, delimiter="\t"):
                if len(row) < 27:
                    continue
                org_names = parse_gkg_organizations(row[14])
                title = parse_page_title(row[26])
                yield {
                    "stamp": stamp,
                    "source": row[3].strip(),
                    "url": row[4],
                    "title": title,
                    "org_names": org_names,
                }


def _hash_key(ticker: str, stratum: str, stamp: str, url: str) -> str:
    return hashlib.sha256(f"{ticker}|{stratum}|{stamp}|{url}".encode("utf-8")).hexdigest()


def _entropy_bits(counter: Counter[str]) -> float:
    total = sum(counter.values())
    if not total:
        return 0.0
    return -sum(
        (count / total) * math.log2(count / total)
        for count in counter.values()
        if count
    )


def _metric_from_bins(
    stamps: list[str],
    availability: dict[str, str],
    bin_stats: dict[str, dict[str, dict[str, object]]],
    ticker: str,
) -> dict[str, object]:
    rows_per_bin: list[int | None] = []
    new_sources_by_bin: list[int | None] = []
    cumulative_sources_by_bin: list[int | None] = []
    source_counts: Counter[str] = Counter()
    seen_sources: set[str] = set()

    for stamp in stamps:
        if availability[stamp] != "available":
            rows_per_bin.append(None)
            new_sources_by_bin.append(None)
            cumulative_sources_by_bin.append(None)
            continue

        stats = bin_stats[stamp][ticker]
        row_count = int(stats["rows"])
        bin_sources = set(stats["sources"])
        rows_per_bin.append(row_count)
        new_sources = bin_sources - seen_sources
        new_sources_by_bin.append(len(new_sources))
        seen_sources |= bin_sources
        cumulative_sources_by_bin.append(len(seen_sources))
        source_counts.update(stats["source_counts"])

    observed = [value for value in rows_per_bin if value is not None]
    active = sum(1 for value in observed if value > 0)
    available_bins = len(observed)
    return {
        "rows": sum(observed),
        "available_bins": available_bins,
        "missing_bins": len(stamps) - available_bins,
        "active_bins": active,
        "active_bin_fraction": active / available_bins if available_bins else None,
        "sparsity_fraction": 1.0 - (active / available_bins) if available_bins else None,
        "median_rows_per_available_bin": statistics.median(observed) if observed else None,
        "distinct_sources": len(source_counts),
        "source_entropy_bits": _entropy_bits(source_counts),
        "rows_per_bin": rows_per_bin,
        "new_sources_by_bin": new_sources_by_bin,
        "cumulative_distinct_sources_by_bin": cumulative_sources_by_bin,
    }


def _load_previous_hashes(path: Path | None) -> set[str]:
    if path is None or not path.exists():
        return set()
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {row["hash"] for row in payload.get("rows", []) if row.get("hash")}


def run_probe(
    *,
    cache_dir: Path,
    output_path: Path,
    fetch_missing: bool,
    timeout: int,
    previous_audit: Path | None,
    audit_candidates_per_issuer: int,
) -> dict[str, object]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    stamps = requested_stamps()
    availability: dict[str, str] = {}
    file_manifest: list[dict[str, object]] = []
    bin_stats: dict[str, dict[str, dict[str, object]]] = {}
    strata_counts = {
        ticker: {"org_and_surface": 0, "org_only": 0, "surface_only": 0}
        for ticker in ISSUERS
    }
    previous_hashes = _load_previous_hashes(previous_audit)
    candidate_heaps: dict[str, list[tuple[int, str, dict[str, object]]]] = defaultdict(list)
    candidate_keys: dict[str, set[str]] = defaultdict(set)

    for stamp in stamps:
        path = cache_dir / f"{stamp}.gkg.csv.zip"
        if path.exists():
            status = "available"
        elif fetch_missing:
            path_or_none, status = fetch_gkg(cache_dir, stamp, timeout=timeout)
            path = path_or_none if path_or_none is not None else path
        else:
            status = "not_cached"

        availability[stamp] = status
        if status != "available":
            file_manifest.append({"stamp": stamp, "status": status})
            continue

        file_manifest.append(
            {
                "stamp": stamp,
                "status": "available",
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
        )
        per_ticker = {
            ticker: {"rows": 0, "sources": set(), "source_counts": Counter()}
            for ticker in ISSUERS
        }

        for record in iter_gkg_rows(path, stamp):
            org_hits, surface_hits = association_hits(
                record["org_names"],
                record["title"],
                record["url"],
            )
            union = org_hits | surface_hits

            for ticker in union:
                stats = per_ticker[ticker]
                stats["rows"] += 1
                source = record["source"]
                if source:
                    stats["sources"].add(source)
                    stats["source_counts"][source] += 1

                if ticker in org_hits and ticker in surface_hits:
                    stratum = "org_and_surface"
                elif ticker in org_hits:
                    stratum = "org_only"
                else:
                    stratum = "surface_only"
                strata_counts[ticker][stratum] += 1

                if stratum == "org_only":
                    key = _hash_key(ticker, stratum, stamp, record["url"])
                    if key not in previous_hashes and key not in candidate_keys[ticker]:
                        candidate_keys[ticker].add(key)
                        matched_orgs = [
                            name
                            for name in record["org_names"]
                            if normalize(name) in ORG_ALIASES[ticker]
                        ]
                        candidate = {
                            "hash": key,
                            "ticker": ticker,
                            "stratum": stratum,
                            "stamp": stamp,
                            "source": source,
                            "url": record["url"],
                            "title": record["title"],
                            "matched_orgs": matched_orgs,
                        }
                        heap = candidate_heaps[ticker]
                        heapq.heappush(heap, (-int(key, 16), key, candidate))
                        if len(heap) > audit_candidates_per_issuer:
                            heapq.heappop(heap)

        bin_stats[stamp] = per_ticker

    windows: dict[str, dict[str, dict[str, object]]] = {}
    day_metrics: dict[str, dict[str, object]] = {}
    for day in REPRESENTATIVE_DAYS:
        day_stamps = [stamp for stamp in stamps if stamp.startswith(day)]
        day_metrics[day] = {
            ticker: _metric_from_bins(day_stamps, availability, bin_stats, ticker)
            for ticker in ISSUERS
        }
        for hour in ANCHOR_HOURS:
            window_key = f"{day}T{hour:02d}:00-{hour:02d}:45Z"
            window_stamps = [f"{day}{hour:02d}{minute:02d}00" for minute in ANCHOR_MINUTES]
            windows[window_key] = {
                ticker: _metric_from_bins(window_stamps, availability, bin_stats, ticker)
                for ticker in ISSUERS
            }

    audit_candidates: dict[str, list[dict[str, object]]] = {}
    for ticker in ISSUERS:
        candidates = [item[2] for item in candidate_heaps.get(ticker, [])]
        audit_candidates[ticker] = sorted(candidates, key=lambda item: item["hash"])

    payload: dict[str, object] = {
        "schema_version": 1,
        "experiment": "LAB-001-market-loom",
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "state": "S10_LAB_READY_redesign_required",
        "purpose": "Expanded GDELT temporal density/source-diversity probe under frozen D-013/D-014 semantics. No detector/model benchmark is included.",
        "not_a_benchmark": True,
        "sampling": {
            "representative_days_utc": list(REPRESENTATIVE_DAYS),
            "anchor_hours_utc": list(ANCHOR_HOURS),
            "minutes_per_anchor": list(ANCHOR_MINUTES),
            "requested_bins": len(stamps),
            "available_bins": sum(1 for status in availability.values() if status == "available"),
            "missing_or_unavailable_bins": [
                stamp for stamp, status in availability.items() if status != "available"
            ],
            "missing_semantics": "Unavailable archive bins are recorded as missing and are never imputed as zero or shifted.",
            "design_rationale": "Eight one-hour windows spaced every three hours across the UTC day; four 15-minute observation bins per window.",
        },
        "clock_contract": {
            "decision_ref": "D-013",
            "canonical_candidate_clock": "15-minute GDELT observation timestamp",
            "publication_time_primary_clock": False,
        },
        "association_contract": {
            "decision_ref": "D-014",
            "output_semantics": "issuer_mention_candidate_not_primary_topic",
            "organization_rule": "Exact normalized V2Organizations match to frozen parent legal-name or major-brand aliases.",
            "surface_fallback_role": "Guarded alias-specific PAGE_TITLE/decoded URL-path recovery for extractor misses.",
            "ambiguous_alias_guard": "T Inc is not an AT&T organization-only alias.",
            "subsidiary_guard": "Micron Ventures is not promoted to Micron parent association.",
            "intel_guard": "Lowercase generic intel surface text is not accepted as Intel Corp.",
            "article_level_posthoc_alias_edits": False,
        },
        "issuer_set": list(ISSUERS),
        "file_provenance": file_manifest,
        "strata_counts_over_expanded_sample": strata_counts,
        "density_by_window": windows,
        "density_by_day": day_metrics,
        "org_only_audit_candidates": {
            "selection": {
                "hash_key": "sha256(ticker|org_only|gdelt_stamp|url)",
                "previous_audit_hashes_excluded": len(previous_hashes),
                "lowest_hash_rows_per_issuer": audit_candidates_per_issuer,
            },
            "rows": audit_candidates,
        },
    }
    write_json_atomic(output_path, payload)
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LAB-001 S10 GDELT density/association evidence probe")
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--previous-audit", type=Path)
    parser.add_argument("--fetch-missing", action="store_true")
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--audit-candidates-per-issuer", type=int, default=5)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    payload = run_probe(
        cache_dir=args.cache,
        output_path=args.output,
        fetch_missing=args.fetch_missing,
        timeout=args.timeout,
        previous_audit=args.previous_audit,
        audit_candidates_per_issuer=args.audit_candidates_per_issuer,
    )
    print(
        json.dumps(
            {
                "output": str(args.output),
                "requested_bins": payload["sampling"]["requested_bins"],
                "available_bins": payload["sampling"]["available_bins"],
                "missing_or_unavailable_bins": payload["sampling"]["missing_or_unavailable_bins"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
