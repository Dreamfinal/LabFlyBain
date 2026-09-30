from __future__ import annotations

import argparse
import json
import os
import sqlite3
from pathlib import Path

from .acquire import download_resumable, inspect_csv_header, write_source_manifest
from .audit import write_news_audit
from .common import repo_root, write_json_atomic
from .config import load_feature_schema, load_frozen_config
from .news import development_article_counts, ingest_fnspid_csv
from .pipeline import (
    acquire_sec_ticker_map,
    build_feature_files,
    build_sec_universe_and_events,
)
from .sec import SecClient
from .splits import parse_z, validate_split_config


def _paths() -> tuple[Path, Path]:
    root = repo_root()
    return root, root / "experiments" / "LAB-001-market-loom"


def _sec_client(config: dict) -> SecClient:
    try:
        return SecClient(
            max_requests_per_second=float(config["sec"]["max_requests_per_second"])
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc


def cmd_verify_config(_: argparse.Namespace) -> int:
    config = load_frozen_config()
    schema = load_feature_schema()
    names = [item["name"] for item in schema["features"]]
    expected = [
        "mentions_5m",
        "mentions_15m",
        "mentions_60m",
        "rate_z_5m",
        "growth_5_vs_prev15",
        "acceleration",
        "unique_publishers_15m",
        "publisher_entropy_60m",
        "unique_clusters_15m",
        "duplicate_ratio_15m",
        "novelty_ratio_15m",
        "silence_fraction_24h",
    ]
    if names != expected:
        raise SystemExit(f"feature schema mismatch: {names}")
    validate_split_config(config["splits"])
    print(json.dumps({"config": "ok", "feature_count": len(names)}, indent=2))
    return 0


def cmd_acquire_fnspid(args: argparse.Namespace) -> int:
    root, experiment = _paths()
    config = load_frozen_config()
    spec = config["fnspid"]
    destination = root / "data" / "raw" / "fnspid" / Path(spec["path"]).name
    artifact = download_resumable(
        spec["url"],
        destination,
        expected_sha256=spec["expected_sha256"],
        timeout=args.timeout,
    )
    inspect_csv_header(destination, spec["required_columns"])
    write_source_manifest(
        experiment / "manifests" / "fnspid-source.json",
        [artifact],
        base_dir=root,
        metadata={
            "dataset": spec["dataset"],
            "commit": spec["commit"],
            "source_path": spec["path"],
        },
    )
    print(json.dumps(artifact.__dict__, indent=2))
    return 0


def cmd_ingest_news(_: argparse.Namespace) -> int:
    root, experiment = _paths()
    config = load_frozen_config()
    spec = config["fnspid"]
    source = root / "data" / "raw" / "fnspid" / Path(spec["path"]).name
    if not source.exists():
        raise SystemExit(f"missing FNSPID source: {source}")
    output = root / "data" / "interim" / "fnspid-news.sqlite3"
    start = parse_z(config["splits"]["warmup_start_utc"])
    end = parse_z(config["splits"]["holdout"][1])
    stats = ingest_fnspid_csv(source, output, start_utc=start, end_utc=end)
    with sqlite3.connect(output) as conn:
        dev_start = parse_z(config["splits"]["development"][0])
        dev_end = parse_z(config["splits"]["development"][1])
        counts = development_article_counts(conn, dev_start, dev_end)
    write_json_atomic(
        experiment / "manifests" / "fnspid-ingestion.json",
        {
            "schema_version": 1,
            "source": str(source.relative_to(root)),
            "output": str(output.relative_to(root)),
            "stats": stats,
            "development_ticker_count": len(counts),
        },
    )
    print(
        json.dumps(
            {"stats": stats, "development_tickers": len(counts)},
            indent=2,
        )
    )
    return 0


def cmd_audit_news(_: argparse.Namespace) -> int:
    root, experiment = _paths()
    config = load_frozen_config()
    db = root / "data" / "interim" / "fnspid-news.sqlite3"
    if not db.exists():
        raise SystemExit(f"missing normalized news DB: {db}")
    payload = write_news_audit(
        db,
        config,
        experiment / "manifests" / "fnspid-data-quality.json",
        repo_root=root,
    )
    print(json.dumps(payload, indent=2))
    return 0


def cmd_check_sec(_: argparse.Namespace) -> int:
    config = load_frozen_config()
    client = _sec_client(config)
    payload = client.get_json(config["sec"]["ticker_exchange_url"])
    print(
        json.dumps(
            {
                "sec_access": "ok",
                "fields": payload.get("fields"),
                "rows": len(payload.get("data", [])),
                "user_agent_from_env": bool(os.environ.get("SEC_USER_AGENT")),
            },
            indent=2,
        )
    )
    return 0


def cmd_acquire_sec_map(_: argparse.Namespace) -> int:
    root, experiment = _paths()
    config = load_frozen_config()
    client = _sec_client(config)
    path = acquire_sec_ticker_map(
        config=config,
        raw_root=root / "data" / "raw" / "sec",
        manifest_path=experiment / "manifests" / "sec-ticker-source.json",
        client=client,
    )
    print(
        json.dumps(
            {"sec_ticker_map": str(path), "status": "verified-json"},
            indent=2,
        )
    )
    return 0


def cmd_build_universe(_: argparse.Namespace) -> int:
    root, experiment = _paths()
    config = load_frozen_config()
    news_db = root / "data" / "interim" / "fnspid-news.sqlite3"
    ticker_map = root / "data" / "raw" / "sec" / "company_tickers_exchange.json"
    if not news_db.exists():
        raise SystemExit(f"missing normalized news DB: {news_db}")
    if not ticker_map.exists():
        raise SystemExit(f"missing SEC ticker map: {ticker_map}")
    client = _sec_client(config)
    result = build_sec_universe_and_events(
        config=config,
        news_db=news_db,
        ticker_map_path=ticker_map,
        raw_root=root / "data" / "raw" / "sec",
        manifest_root=experiment / "manifests",
        client=client,
    )
    print(json.dumps(result, indent=2))
    return 0


def cmd_build_features(_: argparse.Namespace) -> int:
    root, experiment = _paths()
    config = load_frozen_config()
    result = build_feature_files(
        config=config,
        news_db=root / "data" / "interim" / "fnspid-news.sqlite3",
        universe_path=experiment / "manifests" / "issuer-universe.json",
        processed_root=root / "data" / "processed" / "features",
        manifest_path=experiment / "manifests" / "feature-files.json",
    )
    print(json.dumps(result, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="LAB-001 S20 acquisition/normalization harness"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    verify = sub.add_parser("verify-config")
    verify.set_defaults(func=cmd_verify_config)

    fnspid = sub.add_parser("acquire-fnspid")
    fnspid.add_argument("--timeout", type=int, default=120)
    fnspid.set_defaults(func=cmd_acquire_fnspid)

    ingest = sub.add_parser("ingest-news")
    ingest.set_defaults(func=cmd_ingest_news)

    audit = sub.add_parser("audit-news")
    audit.set_defaults(func=cmd_audit_news)

    sec = sub.add_parser("check-sec")
    sec.set_defaults(func=cmd_check_sec)

    sec_map = sub.add_parser("acquire-sec-map")
    sec_map.set_defaults(func=cmd_acquire_sec_map)

    universe = sub.add_parser("build-universe")
    universe.set_defaults(func=cmd_build_universe)

    features = sub.add_parser("build-features")
    features.set_defaults(func=cmd_build_features)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
