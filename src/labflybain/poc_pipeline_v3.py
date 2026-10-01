from __future__ import annotations

import csv
import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Iterable

from .common import repo_root, sha256_file, write_json_atomic
from .config import load_frozen_config_v3, load_implementation_config_v3
from .gdelt_probe import ISSUERS
from .hn_v3 import HNFirstObservedStoreV3
from .reference_v3 import (
    build_reference_bundle_v3,
    reference_unit_calendar_v3,
    validate_reference_bundle_v3,
    write_reference_bundle_v3,
)
from .stream_v3 import (
    FEATURE_NAMES_V3,
    FEATURE_WARMUP,
    StreamRecordV3,
    build_feature_ticks_v3,
    dedupe_exact_stream,
    load_gdelt_v3_records,
    make_tick_range,
    stream_records_from_hn_item,
)


def parse_utc(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    else:
        cleaned = value.strip().replace("Z", "+00:00")
        parsed = datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _default_paths() -> tuple[Path, Path, dict, dict]:
    root = repo_root()
    exp = root / "experiments" / "LAB-001-market-loom"
    config = load_frozen_config_v3()
    implementation = load_implementation_config_v3()
    return root, exp, config, implementation


def load_hn_stream_records_v3(
    store_path: Path,
    *,
    start_utc: datetime,
    end_exclusive_utc: datetime,
) -> tuple[StreamRecordV3, ...]:
    if not store_path.exists():
        return ()
    records: list[StreamRecordV3] = []
    with HNFirstObservedStoreV3(store_path) as store:
        for item in store.iter_items(
            start_utc=start_utc,
            end_exclusive_utc=end_exclusive_utc,
        ):
            records.extend(stream_records_from_hn_item(item))
    return tuple(records)


def _write_feature_csv(path: Path, ticks) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["entity_id", "tick_utc", "active", *FEATURE_NAMES_V3],
        )
        writer.writeheader()
        count = 0
        for tick in ticks:
            writer.writerow(tick.as_row())
            count += 1
    return count


def materialize_raw_features_v3(
    *,
    start_utc: datetime,
    end_exclusive_utc: datetime,
    output_root: Path,
    fetch_gdelt_missing: bool = False,
    gdelt_timeout: int = 60,
) -> dict[str, object]:
    root, exp, config, implementation = _default_paths()
    start = parse_utc(start_utc)
    end = parse_utc(end_exclusive_utc)
    ticks = make_tick_range(start, end)
    if not ticks:
        raise ValueError("Protocol v3 feature range contains no ticks")

    source_start = start - FEATURE_WARMUP
    source_ticks = make_tick_range(source_start, end)
    tickers = tuple(config["universe"]["tickers"])
    cache_dir = root / implementation["paths"]["gdelt_cache"]
    hn_store = root / implementation["paths"]["hn_store"]

    gdelt_records, gdelt_manifest = load_gdelt_v3_records(
        cache_dir=cache_dir,
        tickers=tickers,
        ticks=source_ticks,
        fetch_missing=fetch_gdelt_missing,
        timeout=gdelt_timeout,
    )
    hn_records = load_hn_stream_records_v3(
        hn_store,
        start_utc=source_start,
        end_exclusive_utc=end,
    )
    combined = tuple(
        sorted(
            (*gdelt_records, *hn_records),
            key=lambda item: (
                item.first_observed_at_utc,
                item.entity_ticker,
                item.source_class,
                item.origin_id,
                item.source_record_id,
            ),
        )
    )

    output_root.mkdir(parents=True, exist_ok=True)
    gdelt_manifest_path = output_root / "gdelt-source-manifest.json"
    write_json_atomic(
        gdelt_manifest_path,
        {
            "schema_version": 1,
            "kind": "protocol_v3_gdelt_source_manifest",
            "start_utc": source_start.isoformat(),
            "end_exclusive_utc": end.isoformat(),
            "files": list(gdelt_manifest),
        },
    )

    file_rows: list[dict[str, object]] = []
    for ticker in tickers:
        feature_ticks = build_feature_ticks_v3(
            combined,
            entity_ticker=ticker,
            ticks=ticks,
        )
        feature_path = output_root / f"{ticker}.csv"
        row_count = _write_feature_csv(feature_path, feature_ticks)
        file_rows.append(
            {
                "ticker": ticker,
                "path": str(feature_path.relative_to(root))
                if feature_path.is_relative_to(root)
                else str(feature_path),
                "rows": row_count,
                "sha256": sha256_file(feature_path),
                "active_rows": sum(1 for item in feature_ticks if item.active),
            }
        )

    missing = sum(
        1 for item in gdelt_manifest if item.get("status") != "available"
    )
    payload: dict[str, object] = {
        "schema_version": 1,
        "kind": "protocol_v3_raw_feature_manifest",
        "protocol_version": config["protocol_version"],
        "protocol_config_sha256": sha256_file(exp / "frozen_config_v3.json"),
        "implementation_config_sha256": sha256_file(
            exp / "implementation_config_v3.json"
        ),
        "start_utc": start.isoformat(),
        "end_exclusive_utc": end.isoformat(),
        "expected_ticks_per_ticker": len(ticks),
        "feature_names": list(FEATURE_NAMES_V3),
        "scaled": False,
        "source_warmup_minutes": int(FEATURE_WARMUP.total_seconds() // 60),
        "gdelt_source_manifest": {
            "path": str(gdelt_manifest_path.relative_to(root))
            if gdelt_manifest_path.is_relative_to(root)
            else str(gdelt_manifest_path),
            "sha256": sha256_file(gdelt_manifest_path),
            "expected_bins": len(gdelt_manifest),
            "missing_bins": missing,
        },
        "hn": {
            "store_path": str(hn_store.relative_to(root)),
            "matched_records": len(hn_records),
        },
        "combined_raw_records": len(combined),
        "files": file_rows,
    }
    manifest_path = output_root / "raw-feature-manifest.json"
    write_json_atomic(manifest_path, payload)
    payload["manifest_path"] = (
        str(manifest_path.relative_to(root))
        if manifest_path.is_relative_to(root)
        else str(manifest_path)
    )
    payload["manifest_sha256"] = sha256_file(manifest_path)
    return payload


def validate_raw_feature_manifest_v3(
    manifest: dict[str, object],
) -> dict[str, object]:
    errors: list[str] = []
    expected_features = list(FEATURE_NAMES_V3)
    if manifest.get("feature_names") != expected_features:
        errors.append("feature names do not match frozen Protocol v3 order")
    if manifest.get("scaled") is not False:
        errors.append("S20 raw feature manifest must be unscaled")
    expected_rows = int(manifest.get("expected_ticks_per_ticker", -1))
    files = list(manifest.get("files", []))
    if len(files) != len(ISSUERS):
        errors.append("feature manifest does not cover all ten frozen issuers")
    seen: set[str] = set()
    for row in files:
        row = dict(row)
        ticker = str(row.get("ticker"))
        if ticker in seen:
            errors.append(f"duplicate ticker in feature manifest: {ticker}")
        seen.add(ticker)
        if int(row.get("rows", -1)) != expected_rows:
            errors.append(f"feature row count mismatch for {ticker}")
    if seen != set(ISSUERS):
        errors.append("feature manifest issuer set mismatch")
    return {"valid": not errors, "errors": errors}


def _all_stream_records_for_reference(
    *,
    start_utc: datetime,
    end_exclusive_utc: datetime,
    fetch_gdelt_missing: bool = False,
    gdelt_timeout: int = 60,
) -> tuple[StreamRecordV3, ...]:
    root, _, config, implementation = _default_paths()
    ticks = make_tick_range(start_utc, end_exclusive_utc)
    tickers = tuple(config["universe"]["tickers"])
    gdelt_records, _ = load_gdelt_v3_records(
        cache_dir=root / implementation["paths"]["gdelt_cache"],
        tickers=tickers,
        ticks=ticks,
        fetch_missing=fetch_gdelt_missing,
        timeout=gdelt_timeout,
    )
    hn_records = load_hn_stream_records_v3(
        root / implementation["paths"]["hn_store"],
        start_utc=start_utc,
        end_exclusive_utc=end_exclusive_utc,
    )
    return tuple(
        sorted(
            (*gdelt_records, *hn_records),
            key=lambda item: (
                item.first_observed_at_utc,
                item.entity_ticker,
                item.source_class,
                item.origin_id,
                item.source_record_id,
            ),
        )
    )


def build_reference_bundles_v3(
    *,
    t0_utc: datetime,
    output_root: Path,
    fetch_gdelt_missing: bool = False,
    gdelt_timeout: int = 60,
) -> dict[str, object]:
    root, _, config, _ = _default_paths()
    t0 = parse_utc(t0_utc)
    if any((t0.hour, t0.minute, t0.second, t0.microsecond)):
        raise ValueError("Protocol v3 T0 must be 00:00 UTC")

    context = timedelta(
        hours=int(config["reference"]["context_hours_before_after_day_boundary"])
    )
    evidence_start = t0 - context
    evidence_end = t0 + timedelta(days=28) + context
    records = _all_stream_records_for_reference(
        start_utc=evidence_start,
        end_exclusive_utc=evidence_end,
        fetch_gdelt_missing=fetch_gdelt_missing,
        gdelt_timeout=gdelt_timeout,
    )
    units = reference_unit_calendar_v3(
        t0_utc=t0,
        tickers=config["universe"]["tickers"],
    )
    if len(units) != int(config["reference"]["review_unit_count_expected"]):
        raise AssertionError("reference calendar unit count mismatch")

    outputs: list[dict[str, object]] = []
    for unit in units:
        split = str(unit["split"])
        ticker = str(unit["entity_ticker"])
        entity_day = date.fromisoformat(str(unit["entity_day_utc"]))
        bundle = build_reference_bundle_v3(
            records,
            entity_ticker=ticker,
            entity_day_utc=entity_day,
            context_hours=int(
                config["reference"]["context_hours_before_after_day_boundary"]
            ),
        )
        report = validate_reference_bundle_v3(bundle)
        if not report["valid"]:
            raise ValueError("; ".join(report["errors"]))
        path = output_root / split / ticker / f"{entity_day.isoformat()}.json"
        write_reference_bundle_v3(path, bundle)
        outputs.append(
            {
                "unit_id": unit["unit_id"],
                "split": split,
                "ticker": ticker,
                "day": entity_day.isoformat(),
                "path": str(path.relative_to(root))
                if path.is_relative_to(root)
                else str(path),
                "evidence_count": len(bundle["evidence"]),
                "sha256": sha256_file(path),
            }
        )

    payload = {
        "schema_version": 1,
        "kind": "protocol_v3_reference_bundle_manifest",
        "t0_utc": t0.isoformat(),
        "unit_count": len(outputs),
        "bundles": outputs,
        "judgments_present": False,
        "detector_outputs_used": False,
        "sec_anchors_used": False,
        "market_outcomes_used": False,
    }
    manifest_path = output_root / "reference-bundle-manifest.json"
    write_json_atomic(manifest_path, payload)
    return payload


def protocol_pin_report_v3() -> dict[str, object]:
    root, exp, _, implementation = _default_paths()
    pins = implementation["protocol_pins"]
    actual_protocol = sha256_file(root / pins["protocol_path"])
    actual_config = sha256_file(root / pins["config_path"])
    errors: list[str] = []
    if actual_protocol != pins["protocol_sha256"]:
        errors.append("PROTOCOL_V3.md hash differs from implementation pin")
    if actual_config != pins["config_sha256"]:
        errors.append("frozen_config_v3.json hash differs from implementation pin")
    return {
        "valid": not errors,
        "errors": errors,
        "protocol_sha256": actual_protocol,
        "config_sha256": actual_config,
    }


def check_local_integrity_v3() -> dict[str, object]:
    root, _, _, implementation = _default_paths()
    pin_report = protocol_pin_report_v3()
    hn_path = root / implementation["paths"]["hn_store"]
    if hn_path.exists():
        with HNFirstObservedStoreV3(hn_path) as store:
            hn_report = store.validate_items()
            hn_report["initialized"] = store.is_initialized()
            hn_report["cursor"] = store.cursor()
            hn_report["item_count"] = store.item_count()
            hn_report["poll_count"] = store.poll_count()
            hn_report["holes"] = store.hole_counts()
    else:
        hn_report = {
            "valid": True,
            "initialized": False,
            "cursor": None,
            "item_count": 0,
            "poll_count": 0,
            "holes": {"pending": 0, "resolved": 0, "expired": 0},
            "errors": [],
        }
    return {
        "schema_version": 1,
        "kind": "protocol_v3_local_integrity",
        "protocol_pins": pin_report,
        "hn": hn_report,
        "valid": bool(pin_report["valid"] and hn_report["valid"]),
    }


def _gdelt_shakedown_availability(
    *,
    start_utc: datetime,
    end_utc: datetime,
) -> dict[str, object]:
    root, _, _, implementation = _default_paths()
    cache_dir = root / implementation["paths"]["gdelt_cache"]
    ticks = make_tick_range(start_utc, end_utc)
    missing: list[str] = []
    for tick in ticks:
        stamp = tick.strftime("%Y%m%d%H%M%S")
        if not (cache_dir / f"{stamp}.gkg.csv.zip").exists():
            missing.append(stamp)
    expected = len(ticks)
    missing_fraction = len(missing) / expected if expected else 1.0
    return {
        "expected_bins": expected,
        "missing_bins": len(missing),
        "missing_fraction": missing_fraction,
        "passes": missing_fraction <= 0.01,
        "first_missing_stamps": missing[:20],
    }


def check_shakedown_v3(
    *,
    start_utc: datetime,
    end_utc: datetime,
    build_feature_diagnostic: bool = True,
) -> dict[str, object]:
    root, _, config, implementation = _default_paths()
    start = parse_utc(start_utc)
    end = parse_utc(end_utc)
    duration_hours = (end - start).total_seconds() / 3600.0
    hn_path = root / implementation["paths"]["hn_store"]

    if hn_path.exists():
        with HNFirstObservedStoreV3(hn_path) as store:
            hn_items = store.validate_items()
            hn_gap = store.poll_gap_report(start_utc=start, end_utc=end)
            holes = store.hole_counts()
            hn_initialized = store.is_initialized()
    else:
        hn_items = {"valid": False, "errors": ["HN store missing"]}
        hn_gap = {
            "successful_polls": 0,
            "max_gap_minutes": duration_hours * 60.0,
            "passes_60_minute_gate": False,
        }
        holes = {"pending": 0, "resolved": 0, "expired": 0}
        hn_initialized = False

    gdelt = _gdelt_shakedown_availability(start_utc=start, end_utc=end)
    feature_report: dict[str, object] = {"valid": False, "skipped": True}
    if build_feature_diagnostic:
        output_root = (
            root
            / implementation["paths"]["local_artifacts"]
            / "shakedown-feature-check"
        )
        manifest = materialize_raw_features_v3(
            start_utc=start,
            end_exclusive_utc=end,
            output_root=output_root,
            fetch_gdelt_missing=False,
        )
        feature_report = validate_raw_feature_manifest_v3(manifest)
        feature_report["skipped"] = False

    duration_pass = duration_hours >= float(
        implementation["shakedown"]["hours"]
    )
    expired_pass = holes["expired"] == 0
    passes = all(
        [
            duration_pass,
            hn_initialized,
            bool(hn_items["valid"]),
            bool(hn_gap["passes_60_minute_gate"]),
            expired_pass,
            bool(gdelt["passes"]),
            bool(feature_report["valid"]),
        ]
    )
    return {
        "schema_version": 1,
        "kind": "protocol_v3_shakedown_report",
        "start_utc": start.isoformat(),
        "end_utc": end.isoformat(),
        "duration_hours": duration_hours,
        "duration_passes": duration_pass,
        "hn_initialized": hn_initialized,
        "hn_items": hn_items,
        "hn_poll_gap": hn_gap,
        "hn_holes": holes,
        "gdelt": gdelt,
        "feature_grid": feature_report,
        "passes": passes,
        "scientific_data": False,
        "failure_action": (
            None
            if passes
            else config["data_integrity_gates"]["failure_action"]
        ),
    }


def _next_midnight_after(value: datetime) -> datetime:
    value = parse_utc(value)
    next_date = value.date() + timedelta(days=1)
    return datetime.combine(next_date, time.min, tzinfo=timezone.utc)


def freeze_collection_epoch_v3(
    *,
    shakedown_report: dict[str, object],
    output_path: Path,
) -> dict[str, object]:
    root, exp, config, implementation = _default_paths()
    if output_path.exists():
        raise FileExistsError("collection_epoch_v3.json is write-once")
    if shakedown_report.get("passes") is not True:
        raise ValueError("cannot freeze Protocol v3 epoch before shakedown passes")

    shakedown_start = parse_utc(str(shakedown_report["start_utc"]))
    shakedown_end = parse_utc(str(shakedown_report["end_utc"]))
    t0 = _next_midnight_after(shakedown_end)
    development_end = t0 + timedelta(days=10)
    tuning_end = t0 + timedelta(days=18)
    holdout_end = t0 + timedelta(days=28)

    hn_path = root / implementation["paths"]["hn_store"]
    with HNFirstObservedStoreV3(hn_path) as store:
        hn_continuity = {
            "path": str(hn_path.relative_to(root)),
            "initialized_at_utc": (
                store.initialized_at().isoformat()
                if store.initialized_at() is not None
                else None
            ),
            "cursor_at_epoch_freeze": store.cursor(),
            "item_count_at_epoch_freeze": store.item_count(),
            "poll_count_at_epoch_freeze": store.poll_count(),
        }

    payload = {
        "schema_version": 1,
        "kind": "protocol_v3_collection_epoch",
        "protocol_version": config["protocol_version"],
        "decision_refs": ["D-036", "D-037"],
        "protocol_sha256": sha256_file(exp / "PROTOCOL_V3.md"),
        "frozen_config_v3_sha256": sha256_file(exp / "frozen_config_v3.json"),
        "implementation_config_v3_sha256": sha256_file(
            exp / "implementation_config_v3.json"
        ),
        "shakedown": {
            "start_utc": shakedown_start.isoformat(),
            "end_utc": shakedown_end.isoformat(),
            "passes": True,
        },
        "t0_utc": t0.isoformat(),
        "splits": {
            "development": [t0.isoformat(), development_end.isoformat()],
            "tuning": [development_end.isoformat(), tuning_end.isoformat()],
            "holdout": [tuning_end.isoformat(), holdout_end.isoformat()],
        },
        "scientific_end_exclusive_utc": holdout_end.isoformat(),
        "tickers": list(config["universe"]["tickers"]),
        "date_replacement_allowed": False,
        "posthoc_extension_allowed": False,
        "hn_continuity": hn_continuity,
    }
    write_json_atomic(output_path, payload)
    return payload
