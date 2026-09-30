from __future__ import annotations

import csv
import gzip
import json
import sqlite3
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .common import repo_root, sha256_file, write_json_atomic
from .config import load_feature_schema
from .events import merge_filing_events
from .features import build_feature_stream
from .news import development_article_counts, iter_articles
from .sec import (
    SecClient,
    SecSourceRecord,
    fetch_primary_submission,
    fetch_submission_records_from_primary,
    is_operating_submission,
    merged_event_rows,
    qualifying_filings_from_records,
    verify_acceptance_headers,
)
from .splits import parse_z, split_name
from .universe import (
    TickerMapping,
    build_mapping_index,
    is_nyse_or_nasdaq,
    parse_ticker_exchange_payload,
    resolve_ticker,
    select_universe,
    universe_rows,
)


def _repo_relative(path: Path) -> str:
    root = repo_root().resolve()
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(root))
    except ValueError:
        return str(resolved)


def _source_dict(source: SecSourceRecord) -> dict[str, Any]:
    record = asdict(source)
    record["local_path"] = _repo_relative(Path(source.local_path))
    return record


def acquire_sec_ticker_map(
    *,
    config: dict[str, Any],
    raw_root: Path,
    manifest_path: Path,
    client: SecClient,
) -> Path:
    url = config["sec"]["ticker_exchange_url"]
    destination = raw_root / "company_tickers_exchange.json"
    source = client.download(url, destination)
    payload = json.loads(destination.read_text(encoding="utf-8"))
    parse_ticker_exchange_payload(payload)
    write_json_atomic(
        manifest_path,
        {
            "schema_version": 1,
            "kind": "sec_ticker_exchange",
            "sources": [_source_dict(source)],
        },
    )
    return destination


def _load_resolved_candidates(
    news_db: Path,
    ticker_map_path: Path,
    config: dict[str, Any],
) -> tuple[dict[str, int], dict[str, TickerMapping]]:
    with sqlite3.connect(news_db) as conn:
        dev_start = parse_z(config["splits"]["development"][0])
        dev_end = parse_z(config["splits"]["development"][1])
        counts = development_article_counts(conn, dev_start, dev_end)

    payload = json.loads(ticker_map_path.read_text(encoding="utf-8"))
    rows = parse_ticker_exchange_payload(payload)
    index, ambiguous = build_mapping_index(rows)
    minimum = int(config["universe"]["development_article_minimum"])

    resolved: dict[str, TickerMapping] = {}
    for ticker, count in counts.items():
        if count < minimum:
            continue
        mapping = resolve_ticker(ticker, index, ambiguous)
        if mapping is not None and is_nyse_or_nasdaq(mapping.exchange):
            resolved[ticker] = mapping
    return counts, resolved


def build_sec_universe_and_events(
    *,
    config: dict[str, Any],
    news_db: Path,
    ticker_map_path: Path,
    raw_root: Path,
    manifest_root: Path,
    client: SecClient,
) -> dict[str, Any]:
    counts, resolved = _load_resolved_candidates(news_db, ticker_map_path, config)
    sec_cfg = config["sec"]
    qualifying = set(config["events"]["qualifying_items"])
    selection_start = parse_z(config["splits"]["development"][0])
    selection_end = parse_z(config["splits"]["tuning"][1])
    event_end = parse_z(config["splits"]["holdout"][1])

    records_by_cik: dict[str, list[dict[str, Any]]] = {}
    source_records: list[SecSourceRecord] = []
    event_counts: dict[str, int] = {}
    operating_ciks: set[str] = set()

    unique_ciks = sorted({mapping.cik for mapping in resolved.values()})
    required_entity_type = str(
        config["universe"].get("sec_entity_type", "operating")
    ).strip().lower()
    for cik in unique_ciks:
        primary, primary_source = fetch_primary_submission(
            client,
            cik,
            raw_root / "submissions",
            submissions_template=sec_cfg["submissions_url_template"],
        )
        source_records.append(primary_source)
        if not is_operating_submission(primary, required_entity_type):
            continue
        operating_ciks.add(cik)
        records, historical_sources = fetch_submission_records_from_primary(
            client,
            primary,
            raw_root / "submissions",
            historical_template=sec_cfg["historical_submissions_url_template"],
        )
        records_by_cik[cik] = records
        source_records.extend(historical_sources)
        filings = qualifying_filings_from_records(
            cik,
            records,
            qualifying,
            start_utc=selection_start,
            end_utc=selection_end,
        )
        event_counts[cik] = len(
            merge_filing_events(
                filings, merge_hours=int(config["events"]["merge_hours"])
            )
        )

    operating_resolved = {
        ticker: mapping
        for ticker, mapping in resolved.items()
        if mapping.cik in operating_ciks
    }

    issuers = select_universe(
        counts,
        operating_resolved,
        event_counts,
        issuer_count=int(config["universe"]["issuer_count"]),
        minimum_articles=int(config["universe"]["development_article_minimum"]),
        minimum_events=int(config["universe"]["target_event_minimum_through_2021"]),
    )

    universe_path = manifest_root / "issuer-universe.json"
    write_json_atomic(
        universe_path,
        {
            "schema_version": 1,
            "selection_rule": config["universe"],
            "issuers": universe_rows(issuers),
        },
    )

    verified_all = []
    for issuer in issuers:
        records = records_by_cik[issuer.cik]
        filings = qualifying_filings_from_records(
            issuer.cik,
            records,
            qualifying,
            start_utc=selection_start,
            end_utc=event_end,
        )
        verified, sources = verify_acceptance_headers(
            client,
            filings,
            raw_root / "filing-text",
            submission_text_template=sec_cfg["submission_text_url_template"],
        )
        verified_all.extend(verified)
        source_records.extend(sources)

    merged = merge_filing_events(
        verified_all, merge_hours=int(config["events"]["merge_hours"])
    )
    event_rows = merged_event_rows(merged)
    issuer_by_cik = {issuer.cik: issuer for issuer in issuers}
    for row in event_rows:
        issuer = issuer_by_cik[row["cik"]]
        row["entity_id"] = issuer.entity_id
        row["split"] = split_name(
            datetime.fromisoformat(row["t0_utc"]).astimezone(timezone.utc),
            config["splits"],
        )

    events_path = manifest_root / "sec-events.json"
    write_json_atomic(
        events_path,
        {
            "schema_version": 1,
            "qualifying_items": sorted(qualifying),
            "merge_hours": int(config["events"]["merge_hours"]),
            "events": event_rows,
        },
    )

    source_manifest_path = manifest_root / "sec-sources.json"
    deduped: dict[tuple[str, str], SecSourceRecord] = {
        (source.url, source.sha256): source for source in source_records
    }
    write_json_atomic(
        source_manifest_path,
        {
            "schema_version": 1,
            "sources": [
                _source_dict(source)
                for source in sorted(
                    deduped.values(), key=lambda item: (item.url, item.local_path)
                )
            ],
        },
    )
    return {
        "candidate_tickers": len(resolved),
        "candidate_ciks": len(unique_ciks),
        "operating_candidate_ciks": len(operating_ciks),
        "selected_issuers": len(issuers),
        "verified_filings": len(verified_all),
        "merged_events": len(merged),
        "universe_sha256": sha256_file(universe_path),
        "events_sha256": sha256_file(events_path),
        "source_manifest_sha256": sha256_file(source_manifest_path),
    }


def build_feature_files(
    *,
    config: dict[str, Any],
    news_db: Path,
    universe_path: Path,
    processed_root: Path,
    manifest_path: Path,
) -> dict[str, Any]:
    universe_payload = json.loads(universe_path.read_text(encoding="utf-8"))
    issuers = universe_payload["issuers"]
    schema = load_feature_schema()
    feature_names = [item["name"] for item in schema["features"]]
    warmup_start = parse_z(config["splits"]["warmup_start_utc"])
    emit_start = parse_z(config["splits"]["development"][0])
    end = parse_z(config["splits"]["holdout"][1])

    writers: dict[tuple[str, str], tuple[gzip.GzipFile, csv.DictWriter, Path]] = {}
    records: list[dict[str, Any]] = []
    try:
        with sqlite3.connect(news_db) as conn:
            for issuer in issuers:
                entity_id = issuer["entity_id"]
                ticker = issuer["ticker"]
                article_iter = iter_articles(conn, ticker, warmup_start, end)
                for tick in build_feature_stream(
                    article_iter,
                    entity_id=entity_id,
                    start_utc=warmup_start,
                    emit_start_utc=emit_start,
                    end_utc=end,
                ):
                    split = split_name(tick.tick_utc, config["splits"])
                    if split is None:
                        continue
                    key = (entity_id, split)
                    if key not in writers:
                        path = processed_root / split / f"{entity_id}.csv.gz"
                        path.parent.mkdir(parents=True, exist_ok=True)
                        handle = gzip.open(path, "wt", encoding="utf-8", newline="")
                        writer = csv.DictWriter(
                            handle,
                            fieldnames=["entity_id", "tick_utc", *feature_names],
                        )
                        writer.writeheader()
                        writers[key] = (handle, writer, path)
                    writers[key][1].writerow(tick.as_row(feature_names))
    finally:
        for handle, _, _ in writers.values():
            handle.close()

    for (entity_id, split), (_, _, path) in sorted(writers.items()):
        records.append(
            {
                "entity_id": entity_id,
                "split": split,
                "path": _repo_relative(path),
                "byte_size": path.stat().st_size,
                "sha256": sha256_file(path),
            }
        )
    feature_schema_path = (
        repo_root() / "experiments" / "LAB-001-market-loom" / "feature_schema.json"
    )
    write_json_atomic(
        manifest_path,
        {
            "schema_version": 1,
            "feature_schema_sha256": sha256_file(feature_schema_path),
            "files": records,
        },
    )
    return {
        "issuers": len(issuers),
        "feature_files": len(records),
        "manifest_sha256": sha256_file(manifest_path),
    }
