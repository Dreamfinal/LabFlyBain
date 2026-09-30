from __future__ import annotations

import math
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, Iterator

from .news import NewsArticle, jaccard, normalize_headline, token_trigrams


CADENCE = timedelta(minutes=5)
RATE_HISTORY_BINS = 14 * 24 * 12


@dataclass(frozen=True)
class ClusteredArticle:
    article: NewsArticle
    cluster_id: str


@dataclass(frozen=True)
class FeatureTick:
    entity_id: str
    tick_utc: datetime
    values: tuple[float, ...]

    def as_row(self, feature_names: list[str]) -> dict[str, object]:
        if len(feature_names) != len(self.values):
            raise ValueError("feature schema length mismatch")
        row: dict[str, object] = {
            "entity_id": self.entity_id,
            "tick_utc": self.tick_utc.isoformat(),
        }
        row.update(dict(zip(feature_names, self.values)))
        return row


@dataclass
class _Cluster:
    cluster_id: str
    representative_id: str
    representative_normalized: str
    representative_trigrams: frozenset
    last_seen: datetime


class RollingHeadlineClusterer:
    def __init__(self, lookback: timedelta = timedelta(hours=24), threshold: float = 0.80):
        self.lookback = lookback
        self.threshold = threshold
        self._clusters: dict[str, _Cluster] = {}

    def assign(self, article: NewsArticle) -> str:
        cutoff = article.timestamp_utc - self.lookback
        stale = [cid for cid, cluster in self._clusters.items() if cluster.last_seen < cutoff]
        for cid in stale:
            del self._clusters[cid]

        normalized = normalize_headline(article.title)
        grams = token_trigrams(normalized)
        matches: list[tuple[float, str, _Cluster]] = []
        for cluster in self._clusters.values():
            if grams or cluster.representative_trigrams:
                score = jaccard(grams, cluster.representative_trigrams)
            else:
                score = 1.0 if normalized == cluster.representative_normalized else 0.0
            if score >= self.threshold:
                matches.append((score, cluster.representative_id, cluster))
        if matches:
            matches.sort(key=lambda item: (-item[0], item[1]))
            chosen = matches[0][2]
            chosen.last_seen = article.timestamp_utc
            return chosen.cluster_id

        cluster = _Cluster(
            cluster_id=article.headline_id,
            representative_id=article.headline_id,
            representative_normalized=normalized,
            representative_trigrams=grams,
            last_seen=article.timestamp_utc,
        )
        self._clusters[cluster.cluster_id] = cluster
        return cluster.cluster_id


class RollingIntegerStats:
    def __init__(self, maxlen: int):
        self.maxlen = maxlen
        self.values: deque[int] = deque()
        self.counts: Counter[int] = Counter()

    def append(self, value: int) -> None:
        self.values.append(value)
        self.counts[value] += 1
        if len(self.values) > self.maxlen:
            old = self.values.popleft()
            self.counts[old] -= 1
            if self.counts[old] <= 0:
                del self.counts[old]

    def _weighted_median(self, weighted: list[tuple[float, int]]) -> float:
        total = sum(weight for _, weight in weighted)
        if total == 0:
            return 0.0
        targets = ((total - 1) / 2, total / 2)
        found: list[float] = []
        running = 0
        for value, weight in sorted(weighted, key=lambda item: item[0]):
            previous = running
            running += weight
            for target in targets[len(found):]:
                if previous <= target < running:
                    found.append(float(value))
                else:
                    break
            if len(found) == 2:
                break
        if len(found) == 1:
            found.append(found[0])
        return sum(found[:2]) / 2

    def median_and_mad(self) -> tuple[float, float]:
        if not self.values:
            return 0.0, 0.0
        weighted = [(value, count) for value, count in self.counts.items()]
        median = self._weighted_median(weighted)
        deviations: Counter[float] = Counter()
        for value, count in self.counts.items():
            deviations[abs(value - median)] += count
        mad = self._weighted_median(
            [(value, count) for value, count in deviations.items()]
        )
        return median, mad


def ceil_to_cadence(ts: datetime) -> datetime:
    ts = ts.astimezone(timezone.utc)
    epoch_minutes = int(ts.timestamp() // 60)
    minute_mod = epoch_minutes % 5
    exact_boundary = minute_mod == 0 and ts.second == 0 and ts.microsecond == 0
    if exact_boundary:
        return ts
    add_minutes = 5 - minute_mod
    return ts.replace(second=0, microsecond=0) + timedelta(minutes=add_minutes)


def _entropy(publishers: Counter[str]) -> float:
    total = sum(publishers.values())
    k = len(publishers)
    if total <= 0 or k < 2:
        return 0.0
    entropy = -sum(
        (count / total) * math.log(count / total) for count in publishers.values()
    )
    return entropy / math.log(k)


def _robust_z(current: int, history: RollingIntegerStats) -> float:
    median, mad = history.median_and_mad()
    denominator = max(1.482602218505602 * mad, 1.0)
    return (current - median) / denominator


def build_feature_stream(
    articles: Iterable[NewsArticle],
    *,
    entity_id: str,
    start_utc: datetime,
    emit_start_utc: datetime,
    end_utc: datetime,
) -> Iterator[FeatureTick]:
    if not (start_utc <= emit_start_utc < end_utc):
        raise ValueError("expected start <= emit_start < end")
    ordered = iter(articles)
    pending = next(ordered, None)
    clusterer = RollingHeadlineClusterer()
    rate_history = RollingIntegerStats(RATE_HISTORY_BINS)
    bins: deque[tuple[datetime, list[ClusteredArticle]]] = deque(maxlen=12)
    cluster_occurrences: dict[str, deque[datetime]] = defaultdict(deque)
    previous_growth = 0.0
    last_article_time: datetime | None = None

    tick = ceil_to_cadence(start_utc)
    while tick < end_utc:
        current_articles: list[ClusteredArticle] = []
        while pending is not None and pending.timestamp_utc <= tick:
            if pending.timestamp_utc >= start_utc:
                cid = clusterer.assign(pending)
                current_articles.append(ClusteredArticle(pending, cid))
                cluster_occurrences[cid].append(pending.timestamp_utc)
                last_article_time = pending.timestamp_utc
            pending = next(ordered, None)

        bins.append((tick, current_articles))
        counts = [len(items) for _, items in bins]
        mentions_5m = counts[-1] if counts else 0
        mentions_15m = sum(counts[-3:])
        mentions_60m = sum(counts[-12:])
        rate_z = _robust_z(mentions_5m, rate_history)

        prior_three = counts[-4:-1]
        previous_15m_count = sum(prior_three)
        growth = math.log1p(mentions_5m) - math.log1p(previous_15m_count / 3.0)
        acceleration = growth - previous_growth

        trailing_15 = [article for _, items in list(bins)[-3:] for article in items]
        trailing_60 = [article for _, items in bins for article in items]

        publisher_counts = Counter(
            publisher
            for item in trailing_60
            if (publisher := item.article.publisher.strip())
        )
        unique_publishers_15m = len(
            {
                publisher
                for item in trailing_15
                if (publisher := item.article.publisher.strip())
            }
        )
        publisher_entropy_60m = _entropy(publisher_counts)

        clusters_15m = {item.cluster_id for item in trailing_15}
        unique_clusters_15m = len(clusters_15m)
        duplicate_ratio_15m = 1.0 - unique_clusters_15m / max(mentions_15m, 1)

        prior_window_end = tick - timedelta(minutes=15)
        prior_window_start = prior_window_end - timedelta(hours=24)
        novel = 0
        for cid in clusters_15m:
            occurrences = cluster_occurrences[cid]
            while occurrences and occurrences[0] < prior_window_start:
                occurrences.popleft()
            seen_before_current_15m = any(ts <= prior_window_end for ts in occurrences)
            if not seen_before_current_15m:
                novel += 1
        novelty_ratio_15m = novel / max(unique_clusters_15m, 1)

        if last_article_time is None:
            silence_minutes = 1440.0
        else:
            silence_minutes = max(
                0.0, (tick - last_article_time).total_seconds() / 60.0
            )
        silence_fraction_24h = min(silence_minutes, 1440.0) / 1440.0

        if tick >= emit_start_utc:
            yield FeatureTick(
                entity_id=entity_id,
                tick_utc=tick,
                values=(
                    float(mentions_5m),
                    float(mentions_15m),
                    float(mentions_60m),
                    float(rate_z),
                    float(growth),
                    float(acceleration),
                    float(unique_publishers_15m),
                    float(publisher_entropy_60m),
                    float(unique_clusters_15m),
                    float(duplicate_ratio_15m),
                    float(novelty_ratio_15m),
                    float(silence_fraction_24h),
                ),
            )

        rate_history.append(mentions_5m)
        previous_growth = growth
        tick += CADENCE
