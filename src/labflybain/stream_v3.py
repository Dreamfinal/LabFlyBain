from __future__ import annotations

import hashlib
import html
import json
import math
import re
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Sequence

from .common import sha256_file, sha256_text, write_json_atomic
from .gdelt_probe import ISSUERS, fetch_gkg, iter_gkg_rows, safe_surface_hit
from .news import jaccard, normalize_headline, token_trigrams
from .poc_v2 import ceil_to_minutes, gdelt_stamp_for_tick


CADENCE_MINUTES = 15
CADENCE = timedelta(minutes=CADENCE_MINUTES)
FEATURE_WARMUP_BINS = 96
FEATURE_WARMUP = CADENCE * FEATURE_WARMUP_BINS
NEAR_DUPLICATE_LOOKBACK = timedelta(hours=24)
NEAR_DUPLICATE_THRESHOLD = 0.80

FEATURE_NAMES_V3 = (
    "log_mentions_15m",
    "log_mentions_60m",
    "growth_15m",
    "acceleration_15m",
    "log_unique_origins_60m",
    "origin_growth_60m",
    "log_news_mentions_60m",
    "log_community_mentions_60m",
    "cross_leg_count_60m",
    "duplicate_ratio_60m",
    "novelty_ratio_60m",
    "silence_fraction_24h",
)


@dataclass(frozen=True, order=True)
class StreamRecordV3:
    first_observed_at_utc: datetime
    source_class: str
    source_record_id: str
    entity_ticker: str
    model_entity_id: str
    origin_id: str
    text_surface: str
    url: str
    canonical_content_hash: str
    provenance_id: str


@dataclass(frozen=True)
class ClusteredStreamRecordV3:
    record: StreamRecordV3
    cluster_id: str


@dataclass(frozen=True)
class FeatureTickV3:
    entity_id: str
    tick_utc: datetime
    active: bool
    values: tuple[float, ...]

    def as_row(self) -> dict[str, object]:
        if len(self.values) != len(FEATURE_NAMES_V3):
            raise ValueError("Protocol v3 feature schema length mismatch")
        row: dict[str, object] = {
            "entity_id": self.entity_id,
            "tick_utc": self.tick_utc.isoformat(),
            "active": int(self.active),
        }
        row.update(dict(zip(FEATURE_NAMES_V3, self.values)))
        return row


@dataclass
class _TextClusterV3:
    cluster_id: str
    representative_id: str
    representative_normalized: str
    representative_trigrams: frozenset[tuple[str, str, str]]
    last_seen: datetime


class RollingTextClustererV3:
    def __init__(
        self,
        *,
        lookback: timedelta = NEAR_DUPLICATE_LOOKBACK,
        threshold: float = NEAR_DUPLICATE_THRESHOLD,
    ) -> None:
        self.lookback = lookback
        self.threshold = threshold
        self._clusters: dict[str, _TextClusterV3] = {}

    def assign(self, record: StreamRecordV3) -> str:
        cutoff = record.first_observed_at_utc - self.lookback
        stale = [
            cluster_id
            for cluster_id, cluster in self._clusters.items()
            if cluster.last_seen < cutoff
        ]
        for cluster_id in stale:
            del self._clusters[cluster_id]

        normalized = normalize_headline(record.text_surface)
        grams = token_trigrams(normalized)
        matches: list[tuple[float, str, _TextClusterV3]] = []
        for cluster in self._clusters.values():
            if grams or cluster.representative_trigrams:
                score = jaccard(grams, cluster.representative_trigrams)
            else:
                score = (
                    1.0
                    if normalized == cluster.representative_normalized
                    and bool(normalized)
                    else 0.0
                )
            if score >= self.threshold:
                matches.append((score, cluster.representative_id, cluster))

        if matches:
            matches.sort(key=lambda item: (-item[0], item[1]))
            chosen = matches[0][2]
            chosen.last_seen = record.first_observed_at_utc
            return chosen.cluster_id

        cluster = _TextClusterV3(
            cluster_id=record.source_record_id,
            representative_id=record.source_record_id,
            representative_normalized=normalized,
            representative_trigrams=grams,
            last_seen=record.first_observed_at_utc,
        )
        self._clusters[cluster.cluster_id] = cluster
        return cluster.cluster_id


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")
    return value.astimezone(timezone.utc)


def model_entity_id(ticker: str) -> str:
    if ticker not in ISSUERS:
        raise ValueError(f"ticker is not in frozen Protocol v3 universe: {ticker}")
    return hashlib.sha256(f"LAB-001-v3|{ticker}".encode("utf-8")).hexdigest()[:16]


def canonical_content_hash(
    text_surface: str,
    *,
    source_class: str,
    source_record_id: str,
) -> str:
    normalized = normalize_headline(text_surface)
    if normalized:
        return sha256_text(normalized)
    return sha256_text(f"{source_class}|{source_record_id}")


def clean_html_text(value: str) -> str:
    unescaped = html.unescape(value or "")
    without_tags = re.sub(r"<[^>]+>", " ", unescaped)
    return " ".join(without_tags.split())


def hn_text_surface(item: dict[str, object]) -> str:
    title = clean_html_text(str(item.get("title_first_seen") or ""))
    body = clean_html_text(str(item.get("text_first_seen") or ""))
    return " ".join(part for part in (title, body) if part).strip()


def associate_surface_to_tickers(text_surface: str, url: str) -> tuple[str, ...]:
    return tuple(
        ticker
        for ticker in ISSUERS
        if safe_surface_hit(text_surface, url, ticker)
    )


def stream_records_from_hn_item(item: dict[str, object]) -> tuple[StreamRecordV3, ...]:
    item_id = int(item["item_id"])
    observed = datetime.fromisoformat(str(item["first_observed_at_utc"]))
    observed = _as_utc(observed)
    text_surface = hn_text_surface(item)
    url = str(item.get("url_first_seen") or "")
    author = str(item.get("author_id") or "").strip()
    source_record_id = f"hn:{item_id}"
    content_hash = canonical_content_hash(
        text_surface,
        source_class="community",
        source_record_id=source_record_id,
    )
    records: list[StreamRecordV3] = []
    for ticker in associate_surface_to_tickers(text_surface, url):
        records.append(
            StreamRecordV3(
                first_observed_at_utc=observed,
                source_class="community",
                source_record_id=source_record_id,
                entity_ticker=ticker,
                model_entity_id=model_entity_id(ticker),
                origin_id=f"hn:{author}" if author else "",
                text_surface=text_surface,
                url=url,
                canonical_content_hash=content_hash,
                provenance_id=f"hn:{item_id}:first_observed",
            )
        )
    return tuple(records)


def gdelt_source_record_id(source: str, url: str, title: str) -> str:
    payload = "|".join((source.strip(), url.strip(), title.strip()))
    return f"gdelt:{hashlib.sha256(payload.encode('utf-8')).hexdigest()}"


def stream_records_from_gdelt_row(
    row: dict[str, object],
    *,
    tick_utc: datetime,
) -> tuple[StreamRecordV3, ...]:
    tick = _as_utc(tick_utc)
    title = str(row.get("title") or "")
    url = str(row.get("url") or "")
    source = str(row.get("source") or "").strip()
    source_record_id = gdelt_source_record_id(source, url, title)
    content_hash = canonical_content_hash(
        title,
        source_class="news",
        source_record_id=source_record_id,
    )
    records: list[StreamRecordV3] = []
    for ticker in ISSUERS:
        if not safe_surface_hit(title, url, ticker):
            continue
        records.append(
            StreamRecordV3(
                first_observed_at_utc=tick,
                source_class="news",
                source_record_id=source_record_id,
                entity_ticker=ticker,
                model_entity_id=model_entity_id(ticker),
                origin_id=f"gdelt:{source}" if source else "",
                text_surface=title,
                url=url,
                canonical_content_hash=content_hash,
                provenance_id=f"gdelt:{row.get('stamp', '')}:{source_record_id}",
            )
        )
    return tuple(records)


def dedupe_exact_stream(
    records: Iterable[StreamRecordV3],
) -> tuple[StreamRecordV3, ...]:
    chosen: dict[tuple[str, str], StreamRecordV3] = {}
    for record in records:
        timestamp = _as_utc(record.first_observed_at_utc)
        normalized = StreamRecordV3(
            first_observed_at_utc=timestamp,
            source_class=record.source_class,
            source_record_id=record.source_record_id,
            entity_ticker=record.entity_ticker,
            model_entity_id=record.model_entity_id,
            origin_id=record.origin_id.strip(),
            text_surface=record.text_surface,
            url=record.url,
            canonical_content_hash=record.canonical_content_hash,
            provenance_id=record.provenance_id,
        )
        key = (normalized.entity_ticker, normalized.canonical_content_hash)
        existing = chosen.get(key)
        ordering = (
            normalized.first_observed_at_utc,
            normalized.source_class,
            normalized.origin_id,
            normalized.source_record_id,
        )
        if existing is None:
            chosen[key] = normalized
            continue
        existing_ordering = (
            existing.first_observed_at_utc,
            existing.source_class,
            existing.origin_id,
            existing.source_record_id,
        )
        if ordering < existing_ordering:
            chosen[key] = normalized
    return tuple(
        sorted(
            chosen.values(),
            key=lambda item: (
                item.first_observed_at_utc,
                item.source_class,
                item.origin_id,
                item.source_record_id,
                item.entity_ticker,
            ),
        )
    )


def _cluster_records(
    records: Iterable[StreamRecordV3],
) -> tuple[ClusteredStreamRecordV3, ...]:
    clusterer = RollingTextClustererV3()
    clustered: list[ClusteredStreamRecordV3] = []
    for record in dedupe_exact_stream(records):
        clustered.append(
            ClusteredStreamRecordV3(
                record=record,
                cluster_id=clusterer.assign(record),
            )
        )
    return tuple(clustered)


def _validate_ticks(ticks: Sequence[datetime]) -> tuple[datetime, ...]:
    normalized = tuple(_as_utc(tick) for tick in ticks)
    if not normalized:
        return ()
    if tuple(sorted(normalized)) != normalized:
        raise ValueError("ticks must be sorted")
    if len(set(normalized)) != len(normalized):
        raise ValueError("ticks must be unique")
    for tick in normalized:
        if tick.second or tick.microsecond or tick.minute % CADENCE_MINUTES:
            raise ValueError("ticks must be exact 15-minute UTC boundaries")
    if any(
        right - left != CADENCE
        for left, right in zip(normalized, normalized[1:])
    ):
        raise ValueError("ticks must be contiguous 15-minute boundaries")
    return normalized


def build_feature_ticks_v3(
    records: Iterable[StreamRecordV3],
    *,
    entity_ticker: str,
    ticks: Sequence[datetime],
) -> tuple[FeatureTickV3, ...]:
    if entity_ticker not in ISSUERS:
        raise ValueError(f"ticker is not in frozen Protocol v3 universe: {entity_ticker}")
    normalized_ticks = _validate_ticks(ticks)
    if not normalized_ticks:
        return ()

    entity_records = sorted(
        (record for record in records if record.entity_ticker == entity_ticker),
        key=lambda item: (
            item.first_observed_at_utc,
            item.source_class,
            item.origin_id,
            item.source_record_id,
        ),
    )
    clustered = _cluster_records(entity_records)
    content_buckets: dict[datetime, list[ClusteredStreamRecordV3]] = defaultdict(list)
    provenance_buckets: dict[datetime, list[StreamRecordV3]] = defaultdict(list)
    for item in clustered:
        tick = ceil_to_minutes(item.record.first_observed_at_utc, CADENCE_MINUTES)
        content_buckets[tick].append(item)
    for record in entity_records:
        tick = ceil_to_minutes(record.first_observed_at_utc, CADENCE_MINUTES)
        provenance_buckets[tick].append(record)

    emit_start = normalized_ticks[0]
    final_tick = normalized_ticks[-1]
    current = emit_start - FEATURE_WARMUP
    content_history: deque[
        tuple[datetime, list[ClusteredStreamRecordV3]]
    ] = deque(maxlen=FEATURE_WARMUP_BINS)
    provenance_history: deque[
        tuple[datetime, list[StreamRecordV3]]
    ] = deque(maxlen=FEATURE_WARMUP_BINS)
    cluster_occurrences: dict[str, deque[datetime]] = defaultdict(deque)
    previous_growth = 0.0
    output: list[FeatureTickV3] = []

    while current <= final_tick:
        current_items = sorted(
            content_buckets.get(current, []),
            key=lambda item: (
                item.record.first_observed_at_utc,
                item.record.source_class,
                item.record.origin_id,
                item.record.source_record_id,
            ),
        )
        current_provenance = sorted(
            provenance_buckets.get(current, []),
            key=lambda item: (
                item.first_observed_at_utc,
                item.source_class,
                item.origin_id,
                item.source_record_id,
            ),
        )
        content_history.append((current, current_items))
        provenance_history.append((current, current_provenance))
        for item in current_items:
            cluster_occurrences[item.cluster_id].append(
                item.record.first_observed_at_utc
            )

        cutoff_24h = current - timedelta(hours=24)
        for occurrences in cluster_occurrences.values():
            while occurrences and occurrences[0] < cutoff_24h:
                occurrences.popleft()

        bins = list(content_history)
        provenance_bins = list(provenance_history)
        current_count = len(current_items)
        current_60_items = [
            item for _, items in bins[-4:] for item in items
        ]
        current_60_provenance = [
            item for _, items in provenance_bins[-4:] for item in items
        ]
        previous_45_count = sum(len(items) for _, items in bins[-4:-1])
        growth = math.log1p(current_count) - math.log1p(previous_45_count / 3.0)
        acceleration = growth - previous_growth

        current_origins = {
            record.origin_id
            for record in current_60_provenance
            if record.origin_id
        }
        previous_origins = {
            record.origin_id
            for _, items in provenance_bins[-8:-4]
            for record in items
            if record.origin_id
        }
        news_count = sum(
            1 for item in current_60_items if item.record.source_class == "news"
        )
        community_count = sum(
            1
            for item in current_60_items
            if item.record.source_class == "community"
        )
        active_legs = {
            record.source_class
            for record in current_60_provenance
            if record.source_class in {"news", "community"}
        }

        cluster_ids = {item.cluster_id for item in current_60_items}
        duplicate_ratio = 1.0 - len(cluster_ids) / max(len(current_60_items), 1)

        prior_60_cutoff = current - timedelta(minutes=60)
        novel = 0
        for cluster_id in cluster_ids:
            occurrences = cluster_occurrences[cluster_id]
            seen_before_current_60 = any(
                timestamp <= prior_60_cutoff for timestamp in occurrences
            )
            if not seen_before_current_60:
                novel += 1
        novelty_ratio = novel / max(len(cluster_ids), 1)

        zero_bins = sum(
            1 for _, items in provenance_bins if not items
        )
        silence_fraction = zero_bins / FEATURE_WARMUP_BINS

        if current >= emit_start:
            values = (
                math.log1p(current_count),
                math.log1p(len(current_60_items)),
                growth,
                acceleration,
                math.log1p(len(current_origins)),
                math.log1p(len(current_origins))
                - math.log1p(len(previous_origins)),
                math.log1p(news_count),
                math.log1p(community_count),
                float(len(active_legs)),
                float(duplicate_ratio),
                float(novelty_ratio),
                float(silence_fraction),
            )
            output.append(
                FeatureTickV3(
                    entity_id=model_entity_id(entity_ticker),
                    tick_utc=current,
                    active=bool(current_60_provenance),
                    values=tuple(float(value) for value in values),
                )
            )

        previous_growth = growth
        current += CADENCE

    expected = len(normalized_ticks)
    if len(output) != expected:
        raise AssertionError(
            f"feature tick count mismatch: expected {expected}, got {len(output)}"
        )
    return tuple(output)


def _gdelt_v3_index_path(cache_dir: Path, stamp: str) -> Path:
    return cache_dir / "stream_v3_index" / f"{stamp}.json"


def build_gdelt_v3_index(cache_dir: Path, stamp: str, source_zip: Path) -> Path:
    by_ticker: dict[str, list[dict[str, str]]] = {
        ticker: [] for ticker in ISSUERS
    }
    for row in iter_gkg_rows(source_zip, stamp):
        records = stream_records_from_gdelt_row(
            row,
            tick_utc=datetime.strptime(stamp, "%Y%m%d%H%M%S").replace(
                tzinfo=timezone.utc
            ),
        )
        for record in records:
            by_ticker[record.entity_ticker].append(
                {
                    "source_class": record.source_class,
                    "source_record_id": record.source_record_id,
                    "origin_id": record.origin_id,
                    "text_surface": record.text_surface,
                    "url": record.url,
                    "canonical_content_hash": record.canonical_content_hash,
                    "provenance_id": record.provenance_id,
                }
            )

    output = _gdelt_v3_index_path(cache_dir, stamp)
    write_json_atomic(
        output,
        {
            "schema_version": 1,
            "kind": "gdelt_stream_v3_index",
            "stamp": stamp,
            "source_zip": {
                "bytes": source_zip.stat().st_size,
                "sha256": sha256_file(source_zip),
            },
            "by_ticker": by_ticker,
        },
    )
    return output


def _load_or_build_gdelt_v3_index(
    cache_dir: Path,
    stamp: str,
    source_zip: Path,
) -> dict[str, object]:
    index_path = _gdelt_v3_index_path(cache_dir, stamp)
    if index_path.exists():
        payload = json.loads(index_path.read_text(encoding="utf-8"))
        source = dict(payload.get("source_zip", {}))
        if (
            int(source.get("bytes", -1)) == source_zip.stat().st_size
            and str(source.get("sha256", "")) == sha256_file(source_zip)
        ):
            return payload
    build_gdelt_v3_index(cache_dir, stamp, source_zip)
    return json.loads(index_path.read_text(encoding="utf-8"))


def load_gdelt_v3_records(
    *,
    cache_dir: Path,
    tickers: Sequence[str],
    ticks: Sequence[datetime],
    fetch_missing: bool = False,
    timeout: int = 60,
    index_workers: int = 4,
) -> tuple[tuple[StreamRecordV3, ...], tuple[dict[str, object], ...]]:
    unknown = sorted(set(tickers) - set(ISSUERS))
    if unknown:
        raise ValueError(f"unknown Protocol v3 tickers: {unknown}")
    if index_workers <= 0 or index_workers > 8:
        raise ValueError("index_workers must be between 1 and 8")

    records: list[StreamRecordV3] = []
    manifest: list[dict[str, object]] = []
    available: list[tuple[datetime, str, Path]] = []

    for raw_tick in _validate_ticks(ticks):
        stamp = gdelt_stamp_for_tick(raw_tick)
        source_zip = cache_dir / f"{stamp}.gkg.csv.zip"
        status = "available" if source_zip.exists() else "not_cached"
        if not source_zip.exists() and fetch_missing:
            source_zip, status = fetch_gkg(cache_dir, stamp, timeout=timeout)

        if source_zip is None or status != "available":
            manifest.append({"stamp": stamp, "status": status})
            continue
        available.append((raw_tick, stamp, source_zip))

    missing_indexes = [
        (stamp, source_zip)
        for _, stamp, source_zip in available
        if not _gdelt_v3_index_path(cache_dir, stamp).exists()
    ]
    if missing_indexes:
        workers = min(index_workers, len(missing_indexes))
        with ThreadPoolExecutor(max_workers=workers) as executor:
            list(
                executor.map(
                    lambda item: build_gdelt_v3_index(
                        cache_dir,
                        item[0],
                        item[1],
                    ),
                    missing_indexes,
                )
            )

    for raw_tick, stamp, source_zip in available:
        index = _load_or_build_gdelt_v3_index(cache_dir, stamp, source_zip)
        source_meta = dict(index["source_zip"])
        manifest.append(
            {
                "stamp": stamp,
                "status": "available",
                "bytes": int(source_meta["bytes"]),
                "sha256": str(source_meta["sha256"]),
            }
        )
        by_ticker = dict(index["by_ticker"])
        for ticker in tickers:
            for row in by_ticker.get(ticker, []):
                row = dict(row)
                records.append(
                    StreamRecordV3(
                        first_observed_at_utc=raw_tick,
                        source_class=str(row["source_class"]),
                        source_record_id=str(row["source_record_id"]),
                        entity_ticker=ticker,
                        model_entity_id=model_entity_id(ticker),
                        origin_id=str(row["origin_id"]),
                        text_surface=str(row["text_surface"]),
                        url=str(row["url"]),
                        canonical_content_hash=str(row["canonical_content_hash"]),
                        provenance_id=str(row["provenance_id"]),
                    )
                )

    manifest.sort(key=lambda item: str(item["stamp"]))
    records.sort(
        key=lambda item: (
            item.first_observed_at_utc,
            item.entity_ticker,
            item.source_class,
            item.origin_id,
            item.source_record_id,
        )
    )
    return tuple(records), tuple(manifest)


def make_tick_range(
    start_utc: datetime,
    end_exclusive_utc: datetime,
) -> tuple[datetime, ...]:
    start = _as_utc(start_utc)
    end = _as_utc(end_exclusive_utc)
    if start >= end:
        raise ValueError("expected start < end")
    first = ceil_to_minutes(start, CADENCE_MINUTES)
    ticks: list[datetime] = []
    current = first
    while current < end:
        ticks.append(current)
        current += CADENCE
    return tuple(ticks)
