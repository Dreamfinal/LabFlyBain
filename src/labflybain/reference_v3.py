from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Iterable

from .common import write_json_atomic
from .stream_v3 import StreamRecordV3


PROHIBITED_REFERENCE_KEYS = {
    "detector",
    "score",
    "route",
    "watch",
    "code",
    "fly",
    "sec_anchor",
    "market_price",
    "market_return",
}


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return value.astimezone(timezone.utc)


def _walk_keys(value: object) -> set[str]:
    keys: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            keys.add(str(key).casefold())
            keys |= _walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            keys |= _walk_keys(child)
    return keys


def validate_reference_bundle_v3(bundle: dict[str, object]) -> dict[str, object]:
    keys = _walk_keys(bundle)
    leaked = sorted(PROHIBITED_REFERENCE_KEYS & keys)
    errors: list[str] = []
    if leaked:
        errors.append(f"prohibited reference-bundle keys present: {leaked}")
    evidence = bundle.get("evidence")
    if not isinstance(evidence, list):
        errors.append("reference bundle evidence must be a list")
    return {"valid": not errors, "errors": errors}


def build_reference_bundle_v3(
    records: Iterable[StreamRecordV3],
    *,
    entity_ticker: str,
    entity_day_utc: date,
    context_hours: int = 2,
) -> dict[str, object]:
    day_start = datetime.combine(entity_day_utc, time.min, tzinfo=timezone.utc)
    day_end = day_start + timedelta(days=1)
    evidence_start = day_start - timedelta(hours=context_hours)
    evidence_end = day_end + timedelta(hours=context_hours)

    selected = sorted(
        (
            record
            for record in records
            if record.entity_ticker == entity_ticker
            and evidence_start <= _as_utc(record.first_observed_at_utc) < evidence_end
        ),
        key=lambda item: (
            item.first_observed_at_utc,
            item.source_class,
            item.origin_id,
            item.source_record_id,
        ),
    )
    bundle: dict[str, object] = {
        "schema_version": 1,
        "kind": "protocol_v3_blind_reference_bundle",
        "entity_ticker": entity_ticker,
        "entity_day_utc": entity_day_utc.isoformat(),
        "day_start_utc": day_start.isoformat(),
        "day_end_utc": day_end.isoformat(),
        "context_hours": context_hours,
        "evidence": [
            {
                "source_class": record.source_class,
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
    report = validate_reference_bundle_v3(bundle)
    if not report["valid"]:
        raise ValueError("; ".join(report["errors"]))
    return bundle


def write_reference_bundle_v3(path: Path, bundle: dict[str, object]) -> None:
    report = validate_reference_bundle_v3(bundle)
    if not report["valid"]:
        raise ValueError("; ".join(report["errors"]))
    write_json_atomic(path, bundle)


def reference_unit_calendar_v3(
    *,
    t0_utc: datetime,
    tickers: Iterable[str],
) -> tuple[dict[str, object], ...]:
    t0 = _as_utc(t0_utc)
    if t0.hour or t0.minute or t0.second or t0.microsecond:
        raise ValueError("Protocol v3 T0 must be 00:00 UTC")
    ordered_tickers = tuple(tickers)
    units: list[dict[str, object]] = []
    for day_index in range(1, 29):
        day_start = t0 + timedelta(days=day_index - 1)
        if day_index <= 10:
            split = "development"
        elif day_index <= 18:
            split = "tuning"
        else:
            split = "holdout"
        for ticker in ordered_tickers:
            units.append(
                {
                    "unit_id": f"{split}:{ticker}:{day_start.date().isoformat()}",
                    "split": split,
                    "entity_ticker": ticker,
                    "entity_day_utc": day_start.date().isoformat(),
                }
            )
    return tuple(units)


def assert_reference_split_load_allowed(
    *,
    stage: str,
    split: str,
) -> None:
    normalized_stage = stage.casefold()
    normalized_split = split.casefold()
    if normalized_stage in {"development", "tuning", "training", "fit"} and normalized_split == "holdout":
        raise PermissionError(
            "Protocol v3 holdout reference labels are unavailable to development/tuning code"
        )


def load_reference_labels_v3(
    path: Path,
    *,
    stage: str,
    split: str,
) -> dict[str, object]:
    assert_reference_split_load_allowed(stage=stage, split=split)
    import json

    return json.loads(path.read_text(encoding="utf-8"))
