from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .common import repo_root, sha256_file, write_json_atomic
from .gdelt_probe import ISSUERS
from .poc_v2 import (
    FEATURE_NAMES,
    PocFeatureTick,
    build_poc_feature_ticks,
    fit_robust_scaler,
    load_gdelt_poc_records,
)
from .stream_v3 import (
    load_gdelt_v3_records,
    make_tick_range,
    model_entity_id,
)


CONFIG_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "frozen_config_v3_1_historical_core.json"
)


def _parse_utc(value: str) -> datetime:
    cleaned = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


@dataclass(frozen=True)
class SplitMaterial:
    split: str
    ticker: str
    entity_id: str
    raw_ticks: tuple[PocFeatureTick, ...]
    source_manifest: tuple[dict[str, object], ...]


def _write_feature_csv(
    path: Path,
    *,
    ticker: str,
    raw_ticks: tuple[PocFeatureTick, ...],
    scaler,
) -> dict[str, object]:
    path.parent.mkdir(parents=True, exist_ok=True)
    scaled_names = [f"scaled_{name}" for name in FEATURE_NAMES]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "entity_id",
                "tick_utc",
                *FEATURE_NAMES,
                *scaled_names,
            ],
        )
        writer.writeheader()
        for tick in raw_ticks:
            raw = tick.as_row()
            scaled = scaler.transform(tick.values)
            row = {
                "entity_id": raw["entity_id"],
                "tick_utc": raw["tick_utc"],
            }
            for name, value in zip(FEATURE_NAMES, tick.values):
                row[name] = value
            for name, value in zip(scaled_names, scaled):
                row[name] = value
            writer.writerow(row)
    return {
        "ticker": ticker,
        "entity_id": raw_ticks[0].entity_id if raw_ticks else model_entity_id(ticker),
        "path": str(path.relative_to(repo_root())),
        "rows": len(raw_ticks),
        "sha256": sha256_file(path),
    }


def _reference_bundle(
    *,
    split: str,
    ticker: str,
    replay_start: datetime,
    replay_end: datetime,
    records,
) -> dict[str, object]:
    evidence_start = replay_start - timedelta(minutes=60)
    selected = [
        record
        for record in records
        if record.entity_ticker == ticker
        and evidence_start <= record.first_observed_at_utc < replay_end
    ]
    selected.sort(
        key=lambda item: (
            item.first_observed_at_utc,
            item.origin_id,
            item.source_record_id,
        )
    )
    return {
        "schema_version": 1,
        "kind": "historical_core_v3_1_blind_reference_bundle",
        "split": split,
        "entity_ticker": ticker,
        "model_entity_id": model_entity_id(ticker),
        "replay_start_utc": replay_start.isoformat(),
        "replay_end_exclusive_utc": replay_end.isoformat(),
        "context_start_utc": evidence_start.isoformat(),
        "detector_outputs_present": False,
        "sec_anchors_present": False,
        "market_outcomes_present": False,
        "judgments_present": False,
        "evidence": [
            {
                "source_record_id": record.source_record_id,
                "first_observed_at_utc": record.first_observed_at_utc.isoformat(),
                "origin_id": record.origin_id,
                "text_surface": record.text_surface,
                "url": record.url,
                "provenance_id": record.provenance_id,
            }
            for record in selected
        ],
    }


def build_dataset(*, timeout: int = 60) -> dict[str, object]:
    root = repo_root()
    config = load_config()
    exp = root / "experiments" / "LAB-001-market-loom"
    cache_dir = root / "data" / "cache" / "candidate_gdelt"
    processed = root / "data" / "processed" / "historical-core-v3-1"
    reference_root = processed / "reference"
    feature_root = processed / "features"
    tickers = tuple(config["universe"])

    materials: list[SplitMaterial] = []
    source_files: dict[str, dict[str, object]] = {}

    for split, window in config["windows"].items():
        source_start = _parse_utc(window["source_start_utc"])
        replay_start = _parse_utc(window["replay_start_utc"])
        replay_end = _parse_utc(window["replay_end_exclusive_utc"])
        source_ticks = make_tick_range(source_start, replay_end)
        replay_ticks = make_tick_range(replay_start, replay_end)

        if len(source_ticks) != 40:
            raise ValueError(f"{split}: expected 40 source ticks")
        if len(replay_ticks) != 32:
            raise ValueError(f"{split}: expected 32 replay ticks")

        for ticker in tickers:
            records, manifest = load_gdelt_poc_records(
                cache_dir=cache_dir,
                ticker=ticker,
                ticks=source_ticks,
                fetch_missing=False,
                timeout=timeout,
            )
            missing = [row for row in manifest if row.get("status") != "available"]
            if missing:
                raise RuntimeError(f"{split}/{ticker}: missing GDELT bins: {missing[:3]}")
            for row in manifest:
                source_files[str(row["stamp"])] = dict(row)
            raw_ticks = build_poc_feature_ticks(
                records,
                entity_id=model_entity_id(ticker),
                ticks=replay_ticks,
            )
            if len(raw_ticks) != 32:
                raise AssertionError(f"{split}/{ticker}: expected 32 feature ticks")
            materials.append(
                SplitMaterial(
                    split=split,
                    ticker=ticker,
                    entity_id=model_entity_id(ticker),
                    raw_ticks=raw_ticks,
                    source_manifest=manifest,
                )
            )

    development_ticks = [
        tick
        for material in materials
        if material.split == "development"
        for tick in material.raw_ticks
    ]
    scaler = fit_robust_scaler(development_ticks)

    feature_files: list[dict[str, object]] = []
    for material in materials:
        path = feature_root / material.split / f"{material.ticker}.csv"
        row = _write_feature_csv(
            path,
            ticker=material.ticker,
            raw_ticks=material.raw_ticks,
            scaler=scaler,
        )
        row["split"] = material.split
        feature_files.append(row)

    reference_files: list[dict[str, object]] = []
    for split, window in config["windows"].items():
        replay_start = _parse_utc(window["replay_start_utc"])
        replay_end = _parse_utc(window["replay_end_exclusive_utc"])
        context_start = replay_start - timedelta(minutes=60)
        context_ticks = make_tick_range(context_start, replay_end)
        records, manifest = load_gdelt_v3_records(
            cache_dir=cache_dir,
            tickers=tickers,
            ticks=context_ticks,
            fetch_missing=False,
            timeout=timeout,
        )
        missing = [row for row in manifest if row.get("status") != "available"]
        if missing:
            raise RuntimeError(f"{split}: missing reference GDELT bins")
        for ticker in tickers:
            bundle = _reference_bundle(
                split=split,
                ticker=ticker,
                replay_start=replay_start,
                replay_end=replay_end,
                records=records,
            )
            path = reference_root / split / f"{ticker}.json"
            write_json_atomic(path, bundle)
            reference_files.append(
                {
                    "split": split,
                    "ticker": ticker,
                    "path": str(path.relative_to(root)),
                    "evidence_count": len(bundle["evidence"]),
                    "sha256": sha256_file(path),
                }
            )

    scaler_payload = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_scaler",
        "fit_split": "development",
        "feature_names": list(FEATURE_NAMES),
        "medians": list(scaler.medians),
        "denominators": list(scaler.denominators),
        "clip": [-8.0, 8.0],
    }
    scaler_path = processed / "scaler.json"
    write_json_atomic(scaler_path, scaler_payload)

    payload = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_dataset",
        "protocol_version": config["protocol_version"],
        "config_sha256": sha256_file(CONFIG_PATH),
        "source": {
            "provider": "GDELT",
            "unique_bins": len(source_files),
            "files": [source_files[key] for key in sorted(source_files)],
        },
        "feature_schema": list(FEATURE_NAMES),
        "feature_files": sorted(feature_files, key=lambda row: (row["split"], row["ticker"])),
        "reference_bundles": sorted(reference_files, key=lambda row: (row["split"], row["ticker"])),
        "scaler": {
            "path": str(scaler_path.relative_to(root)),
            "sha256": sha256_file(scaler_path),
            "fit_split": "development",
        },
        "expected": {
            "splits": 3,
            "issuers_per_split": 10,
            "ticks_per_issuer": 32,
            "total_feature_rows": 960,
            "reference_units": 30,
        },
        "evidence_boundary": {
            "detector_outputs_used_for_selection": False,
            "sec_used_for_selection": False,
            "market_outcomes_used": False,
            "model_training": False,
            "benchmark": False,
        },
    }
    manifest_path = exp / "manifests" / "historical-core-v3-1-dataset.json"
    write_json_atomic(manifest_path, payload)
    return payload


def validate_dataset(payload: dict[str, object]) -> dict[str, object]:
    errors: list[str] = []
    expected = dict(payload["expected"])
    feature_files = list(payload["feature_files"])
    refs = list(payload["reference_bundles"])
    if len(feature_files) != int(expected["splits"]) * int(expected["issuers_per_split"]):
        errors.append("feature file count mismatch")
    if sum(int(row["rows"]) for row in feature_files) != int(expected["total_feature_rows"]):
        errors.append("total feature row count mismatch")
    if len(refs) != int(expected["reference_units"]):
        errors.append("reference unit count mismatch")
    if payload["feature_schema"] != list(FEATURE_NAMES):
        errors.append("feature schema mismatch")
    if dict(payload["scaler"]).get("fit_split") != "development":
        errors.append("scaler is not development-only")
    if any(
        bool(dict(payload["evidence_boundary"]).get(key))
        for key in (
            "detector_outputs_used_for_selection",
            "sec_used_for_selection",
            "market_outcomes_used",
            "model_training",
            "benchmark",
        )
    ):
        errors.append("evidence boundary violation")
    return {
        "valid": not errors,
        "errors": errors,
        "feature_files": len(feature_files),
        "feature_rows": sum(int(row["rows"]) for row in feature_files),
        "reference_units": len(refs),
        "source_bins": int(dict(payload["source"])["unique_bins"]),
    }
