from __future__ import annotations

import hashlib
import json
import math
import statistics
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Sequence

from .common import sha256_file, write_json_atomic
from .gdelt_probe import ISSUERS, fetch_gkg, iter_gkg_rows, safe_surface_hit


CADENCE_MINUTES = 15
CADENCE = timedelta(minutes=CADENCE_MINUTES)
SOURCE_HISTORY_BINS = 8

FEATURE_NAMES = (
    "log_mentions_15m",
    "log_mentions_60m",
    "growth_15m",
    "acceleration_15m",
    "log_unique_sources_60m",
    "source_growth_60m",
)


@dataclass(frozen=True, order=True)
class PocNewsRecord:
    timestamp_utc: datetime
    record_id: str
    source: str = ""


@dataclass(frozen=True)
class PocFeatureTick:
    entity_id: str
    tick_utc: datetime
    values: tuple[float, ...]

    def as_row(self) -> dict[str, object]:
        if len(self.values) != len(FEATURE_NAMES):
            raise ValueError("POC v2 feature schema length mismatch")
        row: dict[str, object] = {
            "entity_id": self.entity_id,
            "tick_utc": self.tick_utc.isoformat(),
        }
        row.update(dict(zip(FEATURE_NAMES, self.values)))
        return row


@dataclass(frozen=True)
class RobustScalerV2:
    medians: tuple[float, ...]
    denominators: tuple[float, ...]

    def transform(self, values: Sequence[float]) -> tuple[float, ...]:
        if len(values) != len(self.medians):
            raise ValueError("scaler feature length mismatch")
        return tuple(
            max(-8.0, min(8.0, (float(value) - median) / denominator))
            for value, median, denominator in zip(
                values, self.medians, self.denominators
            )
        )


@dataclass(frozen=True, order=True)
class TargetCandidate:
    t0_utc: datetime
    cik: str
    accession: str


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return value.astimezone(timezone.utc)


def ceil_to_minutes(value: datetime, minutes: int = CADENCE_MINUTES) -> datetime:
    if minutes <= 0 or 60 % minutes != 0:
        raise ValueError("minutes must be a positive divisor of 60")
    ts = _as_utc(value)
    minute_mod = ts.minute % minutes
    exact = minute_mod == 0 and ts.second == 0 and ts.microsecond == 0
    if exact:
        return ts
    add = minutes - minute_mod
    return ts.replace(second=0, microsecond=0) + timedelta(minutes=add)


def floor_to_minutes(value: datetime, minutes: int = CADENCE_MINUTES) -> datetime:
    if minutes <= 0 or 60 % minutes != 0:
        raise ValueError("minutes must be a positive divisor of 60")
    ts = _as_utc(value)
    return ts.replace(
        minute=ts.minute - (ts.minute % minutes),
        second=0,
        microsecond=0,
    )


def episode_ticks(
    anchor_utc: datetime,
    *,
    pre_minutes: int = 120,
    post_minutes: int = 90,
) -> tuple[datetime, ...]:
    anchor = _as_utc(anchor_utc)
    first = ceil_to_minutes(anchor - timedelta(minutes=pre_minutes))
    last = floor_to_minutes(anchor + timedelta(minutes=post_minutes))
    if first > last:
        return ()
    ticks: list[datetime] = []
    current = first
    while current <= last:
        ticks.append(current)
        current += CADENCE
    return tuple(ticks)


def stable_sha256(*parts: object) -> str:
    return hashlib.sha256("|".join(str(part) for part in parts).encode("utf-8")).hexdigest()


def select_positive_candidates(
    candidates: Iterable[TargetCandidate],
    *,
    split: str,
    limit: int = 5,
) -> tuple[TargetCandidate, ...]:
    if limit <= 0:
        raise ValueError("limit must be positive")
    ordered = sorted(
        candidates,
        key=lambda item: (
            stable_sha256(split, item.cik, item.accession),
            item.t0_utc,
            item.accession,
        ),
    )
    return tuple(ordered[:limit])


def utc_four_hour_bucket(value: datetime) -> int:
    return _as_utc(value).hour // 4


def choose_negative_anchor(
    candidates: Iterable[datetime],
    *,
    cik: str,
    positive_anchor_utc: datetime,
) -> datetime | None:
    positive = _as_utc(positive_anchor_utc)
    normalized = sorted({_as_utc(item) for item in candidates})
    if not normalized:
        return None

    preferred = [
        item
        for item in normalized
        if item.weekday() == positive.weekday()
        and utc_four_hour_bucket(item) == utc_four_hour_bucket(positive)
    ]
    pool = preferred or normalized
    return min(pool, key=lambda item: stable_sha256(cik, item.isoformat()))


def far_from_targets(
    anchor_utc: datetime,
    target_times_utc: Iterable[datetime],
    *,
    minimum_hours: int = 24,
) -> bool:
    anchor = _as_utc(anchor_utc)
    threshold = timedelta(hours=minimum_hours)
    return all(
        abs(anchor - _as_utc(target)) >= threshold
        for target in target_times_utc
    )


def dedupe_exact(records: Iterable[PocNewsRecord]) -> tuple[PocNewsRecord, ...]:
    chosen: dict[str, PocNewsRecord] = {}
    for record in records:
        if not record.record_id:
            raise ValueError("record_id is required for exact deduplication")
        normalized = PocNewsRecord(
            timestamp_utc=_as_utc(record.timestamp_utc),
            record_id=record.record_id,
            source=record.source.strip(),
        )
        existing = chosen.get(normalized.record_id)
        if existing is None or (
            normalized.timestamp_utc,
            normalized.source,
        ) < (
            existing.timestamp_utc,
            existing.source,
        ):
            chosen[normalized.record_id] = normalized
    return tuple(sorted(chosen.values()))


def _bucket_records(
    records: Iterable[PocNewsRecord],
) -> dict[datetime, list[PocNewsRecord]]:
    buckets: dict[datetime, list[PocNewsRecord]] = {}
    for record in dedupe_exact(records):
        tick = ceil_to_minutes(record.timestamp_utc)
        buckets.setdefault(tick, []).append(record)
    return buckets


def _raw_values(
    bins: Sequence[list[PocNewsRecord]],
    previous_growth: float,
) -> tuple[tuple[float, ...], float]:
    current_count = len(bins[-1])
    current_60 = sum(len(items) for items in bins[-4:])
    previous_45 = sum(len(items) for items in bins[-4:-1])

    growth = math.log1p(current_count) - math.log1p(previous_45 / 3.0)
    acceleration = growth - previous_growth

    current_sources = {
        record.source
        for items in bins[-4:]
        for record in items
        if record.source
    }
    previous_sources = {
        record.source
        for items in bins[-8:-4]
        for record in items
        if record.source
    }

    values = (
        math.log1p(current_count),
        math.log1p(current_60),
        growth,
        acceleration,
        math.log1p(len(current_sources)),
        math.log1p(len(current_sources)) - math.log1p(len(previous_sources)),
    )
    return values, growth


def build_poc_feature_ticks(
    records: Iterable[PocNewsRecord],
    *,
    entity_id: str,
    ticks: Sequence[datetime],
) -> tuple[PocFeatureTick, ...]:
    if not ticks:
        return ()
    normalized_ticks = tuple(_as_utc(item) for item in ticks)
    if tuple(sorted(normalized_ticks)) != normalized_ticks:
        raise ValueError("ticks must be sorted")
    if len(set(normalized_ticks)) != len(normalized_ticks):
        raise ValueError("ticks must be unique")
    if any(
        right - left != CADENCE
        for left, right in zip(normalized_ticks, normalized_ticks[1:])
    ):
        raise ValueError("ticks must be contiguous 15-minute boundaries")

    buckets = _bucket_records(records)
    emit_start = normalized_ticks[0]
    final_tick = normalized_ticks[-1]

    # Eight source-history bins are needed for the frozen source-growth feature.
    warmup_start = emit_start - CADENCE * SOURCE_HISTORY_BINS
    current = warmup_start
    bins: list[list[PocNewsRecord]] = []
    previous_growth = 0.0
    emitted: list[PocFeatureTick] = []

    while current <= final_tick:
        bins.append(buckets.get(current, []))
        if len(bins) > SOURCE_HISTORY_BINS:
            bins.pop(0)

        padded = [[],] * max(0, SOURCE_HISTORY_BINS - len(bins)) + bins
        values, growth = _raw_values(padded, previous_growth)
        if current >= emit_start:
            emitted.append(
                PocFeatureTick(
                    entity_id=entity_id,
                    tick_utc=current,
                    values=tuple(float(value) for value in values),
                )
            )
        previous_growth = growth
        current += CADENCE

    return tuple(emitted)


def fit_robust_scaler(
    ticks: Iterable[PocFeatureTick],
) -> RobustScalerV2:
    rows = [tick.values for tick in ticks]
    if not rows:
        raise ValueError("cannot fit scaler without feature ticks")
    if any(len(row) != len(FEATURE_NAMES) for row in rows):
        raise ValueError("feature schema length mismatch")

    medians: list[float] = []
    denominators: list[float] = []
    for column in zip(*rows):
        median = float(statistics.median(column))
        deviations = [abs(float(value) - median) for value in column]
        mad = float(statistics.median(deviations))
        medians.append(median)
        denominators.append(max(1.482602218505602 * mad, 0.25))
    return RobustScalerV2(tuple(medians), tuple(denominators))


def gdelt_stamp_for_tick(tick_utc: datetime) -> str:
    tick = _as_utc(tick_utc)
    if tick.second or tick.microsecond or tick.minute % CADENCE_MINUTES:
        raise ValueError("GDELT POC tick must be an exact 15-minute UTC boundary")
    return tick.strftime("%Y%m%d%H%M%S")


def episode_source_ticks(anchor_utc: datetime) -> tuple[datetime, ...]:
    """Return acquisition ticks, including the 8-bin source-feature warmup."""
    emitted = episode_ticks(anchor_utc)
    if not emitted:
        return ()
    first = emitted[0] - CADENCE * SOURCE_HISTORY_BINS
    current = first
    ticks: list[datetime] = []
    while current <= emitted[-1]:
        ticks.append(current)
        current += CADENCE
    return tuple(ticks)


def gdelt_poc_record_id(source: str, url: str, title: str) -> str:
    return stable_sha256(source.strip(), url.strip(), title.strip())


def _gdelt_poc_index_path(cache_dir: Path, stamp: str) -> Path:
    return cache_dir / "poc_v2_index" / f"{stamp}.json"


def _build_gdelt_poc_index(cache_dir: Path, stamp: str, path: Path) -> Path:
    index_path = _gdelt_poc_index_path(cache_dir, stamp)
    by_ticker: dict[str, list[dict[str, str]]] = {
        ticker: [] for ticker in ISSUERS
    }
    for row in iter_gkg_rows(path, stamp):
        title = str(row["title"])
        url = str(row["url"])
        source = str(row["source"])
        for ticker in ISSUERS:
            if not safe_surface_hit(title, url, ticker):
                continue
            by_ticker[ticker].append(
                {
                    "record_id": gdelt_poc_record_id(source, url, title),
                    "source": source,
                }
            )
    write_json_atomic(
        index_path,
        {
            "schema_version": 1,
            "stamp": stamp,
            "source_zip": {
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            },
            "by_ticker": by_ticker,
        },
    )
    return index_path


def _load_or_build_gdelt_poc_index(
    cache_dir: Path,
    stamp: str,
    path: Path,
) -> dict[str, object]:
    index_path = _gdelt_poc_index_path(cache_dir, stamp)
    if not index_path.exists():
        _build_gdelt_poc_index(cache_dir, stamp, path)
    return json.loads(index_path.read_text(encoding="utf-8"))


def load_gdelt_poc_records(
    *,
    cache_dir: Path,
    ticker: str,
    ticks: Sequence[datetime],
    fetch_missing: bool = False,
    timeout: int = 60,
    download_workers: int = 4,
    index_workers: int = 4,
) -> tuple[tuple[PocNewsRecord, ...], tuple[dict[str, object], ...]]:
    if ticker not in ISSUERS:
        raise ValueError(f"ticker is not in frozen POC universe: {ticker}")
    if download_workers <= 0 or download_workers > 8:
        raise ValueError("download_workers must be between 1 and 8")
    if index_workers <= 0 or index_workers > 8:
        raise ValueError("index_workers must be between 1 and 8")

    entries: list[tuple[datetime, str, Path]] = []
    missing_stamps: list[str] = []
    seen_missing: set[str] = set()
    for raw_tick in ticks:
        tick = _as_utc(raw_tick)
        stamp = gdelt_stamp_for_tick(tick)
        path = cache_dir / f"{stamp}.gkg.csv.zip"
        entries.append((tick, stamp, path))
        if fetch_missing and not path.exists() and stamp not in seen_missing:
            seen_missing.add(stamp)
            missing_stamps.append(stamp)

    fetch_status: dict[str, str] = {}
    if missing_stamps:
        def _fetch(stamp: str) -> tuple[str, str]:
            _, status = fetch_gkg(cache_dir, stamp, timeout=timeout)
            return stamp, status

        workers = min(download_workers, len(missing_stamps))
        with ThreadPoolExecutor(max_workers=workers) as executor:
            for stamp, status in executor.map(_fetch, missing_stamps):
                fetch_status[stamp] = status

    available: list[tuple[datetime, str, Path]] = []
    manifest: list[dict[str, object]] = []
    for tick, stamp, path in entries:
        if path.exists():
            status = "available"
        elif fetch_missing:
            status = fetch_status.get(stamp, "not_cached")
        else:
            status = "not_cached"

        if status != "available":
            manifest.append({"stamp": stamp, "status": status})
            continue
        available.append((tick, stamp, path))

    missing_indexes = [
        (stamp, path)
        for _, stamp, path in available
        if not _gdelt_poc_index_path(cache_dir, stamp).exists()
    ]
    if missing_indexes:
        def _index(item: tuple[str, Path]) -> None:
            stamp, path = item
            _build_gdelt_poc_index(cache_dir, stamp, path)

        workers = min(index_workers, len(missing_indexes))
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(executor.map(_index, missing_indexes))

    records: list[PocNewsRecord] = []
    for tick, stamp, path in available:
        index = _load_or_build_gdelt_poc_index(cache_dir, stamp, path)
        source_zip = dict(index["source_zip"])
        manifest.append(
            {
                "stamp": stamp,
                "status": "available",
                "bytes": int(source_zip["bytes"]),
                "sha256": str(source_zip["sha256"]),
            }
        )
        by_ticker = dict(index["by_ticker"])
        for item in by_ticker.get(ticker, []):
            records.append(
                PocNewsRecord(
                    timestamp_utc=tick,
                    record_id=str(item["record_id"]),
                    source=str(item["source"]),
                )
            )

    manifest.sort(key=lambda item: str(item["stamp"]))
    return dedupe_exact(records), tuple(manifest)


def is_observable_target(
    records: Iterable[PocNewsRecord],
    *,
    t0_utc: datetime,
    pre_minutes: int = 60,
    post_minutes: int = 120,
) -> bool:
    t0 = _as_utc(t0_utc)
    start = t0 - timedelta(minutes=pre_minutes)
    end = t0 + timedelta(minutes=post_minutes)
    return any(start <= _as_utc(record.timestamp_utc) <= end for record in records)


def episode_has_activity(
    records: Iterable[PocNewsRecord],
    *,
    emitted_ticks: Sequence[datetime],
) -> bool:
    if not emitted_ticks:
        return False
    start = _as_utc(emitted_ticks[0])
    end = _as_utc(emitted_ticks[-1])
    return any(start <= _as_utc(record.timestamp_utc) <= end for record in records)


def source_manifest_complete(manifest: Sequence[dict[str, object]]) -> bool:
    return bool(manifest) and all(item.get("status") == "available" for item in manifest)


def weekly_negative_candidates(
    *,
    positive_anchor_utc: datetime,
    cik: str,
    split_start_utc: datetime,
    split_end_exclusive_utc: datetime,
    weeks_max: int = 26,
) -> tuple[datetime, ...]:
    if weeks_max <= 0:
        raise ValueError("weeks_max must be positive")
    split_start = _as_utc(split_start_utc)
    split_end = _as_utc(split_end_exclusive_utc)
    if not split_start < split_end:
        raise ValueError("split bounds must be increasing")

    base = floor_to_minutes(positive_anchor_utc)
    candidates: list[datetime] = []
    for week in range(1, weeks_max + 1):
        for sign in (-1, 1):
            anchor = base + timedelta(weeks=sign * week)
            required = episode_source_ticks(anchor)
            if not required:
                continue
            if required[0] < split_start or required[-1] >= split_end:
                continue
            candidates.append(anchor)

    return tuple(
        sorted(
            set(candidates),
            key=lambda item: stable_sha256(cik, item.isoformat()),
        )
    )
