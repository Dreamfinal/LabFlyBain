"""Bounded causal clustering for the LAB-002 development path.

This module intentionally contains no network, embedding, or language-model
dependency.  It consumes events in receive order and records assignments as an
append-only causal log.  The defaults are development values from D-094, not a
frozen LAB-002 protocol: a 1,800 second recent window, a 0.75 weighted-Jaccard
threshold, and at most 64 lexical candidates per observation.

``Clusterer.apply`` accepts either a small normalized event mapping or the
nested ``commit`` mapping emitted by Bluesky Jetstream.  The collector can
therefore change transport details without changing the clustering contract.
"""

from __future__ import annotations

import copy
import hashlib
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Iterable, Mapping
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit


DEFAULT_WINDOW_SECONDS = 1_800
DEFAULT_LEXICAL_THRESHOLD = 0.75
DEFAULT_MAX_CANDIDATES = 64
DEFAULT_MIN_EXACT_TEXT_TOKENS = 3

# The collector/replay path uses the local monotonic receive clock for causal
# decisions.  The legacy provider-time domain remains available only for
# backwards-compatible synthetic/reproduction inputs; provider ``time_us`` is
# always retained as metadata.
CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS = "received_monotonic_ns"
CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US = "legacy_provider_time_us"
_CLOCK_DOMAINS = frozenset({CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS, CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US})

_URL_RE = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
_TOKEN_RE = re.compile(r"[#＃][\w\-]+|[$＄][A-Za-z][A-Za-z0-9_.-]*|[\w]+", re.UNICODE)
_TRAILING_URL_PUNCTUATION = ".,;:!?)]}"

# Tracking keys are deliberately fixed and small.  In particular ``ref`` is
# meaningful for many publisher URLs and is intentionally preserved.
_TRACKING_QUERY_KEYS = frozenset(
    {
        "fbclid",
        "gclid",
        "dclid",
        "msclkid",
        "igshid",
        "mc_cid",
        "mc_eid",
        "vero_id",
        "vero_conv",
        "_ga",
    }
)
_GENERIC_TAGS = frozenset(
    {
        "all",
        "breaking",
        "business",
        "crypto",
        "finance",
        "markets",
        "news",
        "stocks",
        "trading",
        "update",
        "world",
    }
)
_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "but",
        "by",
        "for",
        "from",
        "has",
        "have",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "their",
        "this",
        "to",
        "was",
        "were",
        "with",
    }
)

_BROAD_URL_SEGMENTS = frozenset(
    {
        "all",
        "archive",
        "archives",
        "author",
        "authors",
        "category",
        "categories",
        "channel",
        "channels",
        "discover",
        "feed",
        "feeds",
        "home",
        "homepage",
        "index",
        "markets",
        "news",
        "profile",
        "profiles",
        "search",
        "section",
        "sections",
        "tag",
        "tags",
        "topic",
        "topics",
        "trending",
        "user",
        "users",
        "video",
        "videos",
        "world",
    }
)
_BROAD_URL_PREFIXES = frozenset(
    {
        "author",
        "authors",
        "category",
        "categories",
        "channel",
        "channels",
        "profile",
        "profiles",
        "search",
        "section",
        "sections",
        "tag",
        "tags",
        "topic",
        "topics",
        "user",
        "users",
    }
)
_BROAD_URL_TAILS = frozenset(
    {
        "article",
        "articles",
        "feed",
        "feeds",
        "home",
        "homepage",
        "index",
        "news",
        "posts",
        "search",
        "stories",
        "tag",
        "tags",
        "topic",
        "topics",
        "videos",
    }
)
_DEEP_NAVIGATION_URL_SEGMENTS = frozenset(
    {
        "author",
        "authors",
        "category",
        "categories",
        "channel",
        "channels",
        "hashtag",
        "index",
        "live",
        "profile",
        "profiles",
        "search",
        "section",
        "sections",
        "station",
        "stream",
        "tag",
        "tags",
        "topic",
        "topics",
        "user",
        "users",
    }
)


def normalize_text(value: str | None) -> str:
    """Apply the shared cheap text normalization used by all text anchors."""

    if not value:
        return ""
    return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def normalize_url(value: str | None) -> str | None:
    """Canonicalize an external HTTP(S) URL while preserving meaningful query."""

    if not value:
        return None
    value = unicodedata.normalize("NFKC", str(value)).strip().rstrip(_TRAILING_URL_PUNCTUATION)
    try:
        parts = urlsplit(value)
    except ValueError:
        return None
    if parts.scheme.casefold() not in {"http", "https"} or not parts.hostname:
        return None
    try:
        host = parts.hostname.casefold()
        port = parts.port
    except ValueError:
        return None
    netloc = host
    if parts.username or parts.password:
        # External URLs containing credentials are not useful content anchors.
        return None
    if port is not None and not ((parts.scheme.casefold() == "http" and port == 80) or (parts.scheme.casefold() == "https" and port == 443)):
        netloc = f"{netloc}:{port}"
    path = parts.path or "/"
    if path != "/":
        path = path.rstrip("/") or "/"
    query = urlencode(
        [(key, val) for key, val in parse_qsl(parts.query, keep_blank_values=True) if key.casefold() not in _TRACKING_QUERY_KEYS and not key.casefold().startswith("utm_")],
        doseq=True,
    )
    return urlunsplit((parts.scheme.casefold(), netloc, path, query, ""))


def is_specific_url(value: str | None) -> bool:
    """Return whether a canonical URL identifies content narrowly enough to merge.

    Home/root, section/index, profile/channel, search, tag/topic and recurring
    live/stream/station URLs are useful evidence for an audit packet but are too
    broad to be decisive story anchors, including when the marker is deep in a
    path.  The structural Bluesky post URL shape remains decisive.  This uses
    URL shape only and never follows links or consults publisher-specific
    knowledge.
    """

    canonical = normalize_url(value)
    if not canonical:
        return False
    parts = urlsplit(canonical)
    segments = [unquote(segment).casefold() for segment in parts.path.split("/") if segment]
    if not segments:
        return False
    normalized_segments = [segment.rsplit(".", 1)[0] if "." in segment else segment for segment in segments]
    if (
        parts.hostname == "bsky.app"
        and len(normalized_segments) == 4
        and normalized_segments[0] == "profile"
        and normalized_segments[2] == "post"
        and normalized_segments[3]
    ):
        return True
    if any(segment in _DEEP_NAVIGATION_URL_SEGMENTS for segment in normalized_segments):
        return False
    if len(segments) == 1 and normalized_segments[0] in _BROAD_URL_SEGMENTS:
        return False
    if segments[0] in _BROAD_URL_PREFIXES and len(segments) <= 2:
        return False
    if segments[0].startswith("@") and len(segments) <= 2:
        return False
    if normalized_segments[-1] in _BROAD_URL_TAILS and len(segments) <= 3:
        return False
    if len(segments) <= 2 and all(segment in _BROAD_URL_SEGMENTS for segment in normalized_segments):
        return False
    return True


def informative_exact_text(normalized: str, *, min_tokens: int = DEFAULT_MIN_EXACT_TEXT_TOKENS) -> bool:
    """Apply the development information guard for exact-text anchors.

    A short phrase or generic slogan may recur across unrelated posts.  A
    cashtag/number marker can supply information with one fewer lexical token,
    but a marker by itself is still too broad to force a merge.
    """

    if min_tokens < 1:
        raise ValueError("min_tokens must be positive")
    tokens = _tokenize(normalized)
    if len(tokens) >= min_tokens:
        return True
    marker_count = sum(token.startswith(("$", "#")) or token.isdigit() for token in tokens)
    return len(tokens) >= max(2, min_tokens - 1) and marker_count > 0


def _hash_text(normalized: str) -> str | None:
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest() if normalized else None


def _tokenize(normalized: str) -> tuple[str, ...]:
    tokens: set[str] = set()
    for raw in _TOKEN_RE.findall(normalized):
        token = raw.casefold().replace("＃", "#").replace("＄", "$")
        if token.startswith("#"):
            if len(token) > 1 and token[1:] not in _GENERIC_TAGS:
                tokens.add(token)
        elif token.startswith("$"):
            if len(token) > 1:
                tokens.add(token)
        elif token not in _STOPWORDS and len(token) > 1:
            tokens.add(token)
    return tuple(sorted(tokens))


def _token_weight(token: str) -> int:
    if token.startswith(("#", "$")):
        return 3
    if token.isdigit():
        return 2
    return 1


def _weighted_jaccard(left: Mapping[str, int], right: Mapping[str, int]) -> float:
    keys = set(left) | set(right)
    if not keys:
        return 0.0
    numerator = sum(min(left.get(key, 0), right.get(key, 0)) for key in keys)
    denominator = sum(max(left.get(key, 0), right.get(key, 0)) for key in keys)
    return numerator / denominator if denominator else 0.0


def _deep_urls(value: Any) -> set[str]:
    """Extract HTTP(S) URLs from facets/embed structures without following them."""

    found: set[str] = set()
    if isinstance(value, str):
        for match in _URL_RE.findall(value):
            canonical = normalize_url(match)
            if canonical:
                found.add(canonical)
        return found
    if isinstance(value, Mapping):
        for key, child in value.items():
            if key.casefold() in {"uri", "url", "link", "href"} and isinstance(child, str):
                canonical = normalize_url(child)
                if canonical:
                    found.add(canonical)
            else:
                found.update(_deep_urls(child))
        return found
    if isinstance(value, (list, tuple)):
        for child in value:
            found.update(_deep_urls(child))
    return found


def _embedded_target(value: Any) -> tuple[str | None, str | None]:
    """Find a native quote target, including recordWithMedia nesting."""

    if isinstance(value, Mapping):
        uri = value.get("uri")
        if isinstance(uri, str) and uri.startswith("at://"):
            cid = value.get("cid")
            return uri, str(cid) if cid is not None else None
        # In recordWithMedia the quote record is nested under record.record.
        for key in ("record", "quote", "target"):
            if key in value:
                target = _embedded_target(value[key])
                if target[0]:
                    return target
        for child in value.values():
            target = _embedded_target(child)
            if target[0]:
                return target
    elif isinstance(value, (list, tuple)):
        for child in value:
            target = _embedded_target(child)
            if target[0]:
                return target
    return None, None


def _first(value: Mapping[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in value and value[key] is not None:
            return value[key]
    return None


@dataclass(frozen=True)
class ClusterConfig:
    """Development parameters; all values remain explicitly configurable."""

    window_seconds: int = DEFAULT_WINDOW_SECONDS
    threshold: float = DEFAULT_LEXICAL_THRESHOLD
    max_candidates: int = DEFAULT_MAX_CANDIDATES
    min_exact_text_tokens: int = DEFAULT_MIN_EXACT_TEXT_TOKENS

    def __post_init__(self) -> None:
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if not 0.0 < self.threshold <= 1.0:
            raise ValueError("threshold must be in (0, 1]")
        if self.max_candidates <= 0:
            raise ValueError("max_candidates must be positive")
        if self.min_exact_text_tokens <= 0:
            raise ValueError("min_exact_text_tokens must be positive")


@dataclass
class _Record:
    uri: str
    cid: str | None
    account: str
    cluster_id: str
    text: str
    normalized_text: str
    normalized_text_hash: str | None
    urls: tuple[str, ...]
    tokens: tuple[str, ...]
    target_uri: str | None = None
    target_cid: str | None = None
    quote: bool = False
    active: bool = True
    event_index: int = 0
    time_us: int = 0
    decision_clock: int = 0
    decision_clock_domain: str = CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US


@dataclass
class _Cluster:
    cluster_id: str
    first_event_index: int
    first_time_us: int
    last_time_us: int
    first_decision_clock: int
    last_decision_clock: int
    decision_clock_domain: str
    records: dict[str, _Record] = field(default_factory=dict)
    observations: list[dict[str, Any]] = field(default_factory=list)
    activity: list[dict[str, Any]] = field(default_factory=list)
    token_weights: dict[str, int] = field(default_factory=dict)
    accounts: set[str] = field(default_factory=set)

    def refresh_tokens(self) -> None:
        weights: dict[str, int] = {}
        for record in self.records.values():
            if not record.active:
                continue
            for token in record.tokens:
                weights[token] = max(weights.get(token, 0), _token_weight(token))
        self.token_weights = weights


class Clusterer:
    """Causal strong-anchor clusterer with bounded deterministic lexical fallback."""

    def __init__(self, config: ClusterConfig | None = None, **config_kwargs: Any) -> None:
        self.config = config or ClusterConfig(**config_kwargs)
        if config is not None and config_kwargs:
            raise TypeError("pass config or keyword parameters, not both")
        self._clusters: dict[str, _Cluster] = {}
        self._active: dict[str, _Record] = {}
        self._observed_originals: dict[str, _Record] = {}
        self._text_index: dict[str, set[str]] = defaultdict(set)
        self._url_index: dict[str, set[str]] = defaultdict(set)
        self._target_index: dict[str, set[str]] = defaultdict(set)
        self._token_index: dict[str, set[str]] = defaultdict(set)
        self._seen_events: set[str] = set()
        self._history: list[Mapping[str, Any]] = []
        self._audit: list[Mapping[str, Any]] = []
        self._event_index = 0
        self._last_time_us: int | None = None
        self._last_decision_clock: int | None = None
        self._clock_domain: str | None = None

    @property
    def history(self) -> tuple[Mapping[str, Any], ...]:
        return tuple(self._history)

    @property
    def assignments(self) -> tuple[Mapping[str, Any], ...]:
        """Compatibility alias used by replay/audit callers."""

        return self.history

    @property
    def observations(self) -> tuple[dict[str, Any], ...]:
        """Historical original-post create rows, in causal receive order."""

        return self.original_observations()

    def audit_log(self) -> tuple[Mapping[str, Any], ...]:
        """Return accepted and rejected first-seen event decisions for audit use."""

        return tuple(self._audit)

    def apply(self, event: Mapping[str, Any]) -> dict[str, Any] | None:
        """Process one event in receive order and return its accepted assignment.

        Duplicate events and unsupported/unresolvable events return ``None``.
        Their first-seen decision is still available through ``audit_log``.
        """

        parsed = self._parse(event)
        fingerprint = self._fingerprint(parsed, event)
        if fingerprint in self._seen_events:
            return None
        self._seen_events.add(fingerprint)
        self._event_index += 1
        index = self._event_index
        time_us = parsed["time_us"]
        decision_clock = parsed["decision_clock"]
        decision_clock_domain = parsed["decision_clock_domain"]
        if self._clock_domain is None:
            self._clock_domain = decision_clock_domain
        elif self._clock_domain != decision_clock_domain:
            raise ValueError(
                f"decision clock domain changed from {self._clock_domain!r} to {decision_clock_domain!r}"
            )
        regression = self._last_time_us is not None and time_us < self._last_time_us
        decision_clock_regression = (
            self._last_decision_clock is not None and decision_clock < self._last_decision_clock
        )
        parsed["decision_clock_regression"] = decision_clock_regression
        if self._last_time_us is None or time_us > self._last_time_us:
            self._last_time_us = time_us
        if self._last_decision_clock is None or decision_clock > self._last_decision_clock:
            self._last_decision_clock = decision_clock
        operation = parsed["operation"]

        if operation not in {"create", "update", "delete"}:
            return self._reject(index, parsed, "unsupported_operation", regression)
        if parsed["collection"] not in {"app.bsky.feed.post", "app.bsky.feed.repost"}:
            return self._reject(index, parsed, "unsupported_collection", regression)
        if operation == "delete":
            return self._delete(index, parsed, regression)
        if parsed["collection"] == "app.bsky.feed.repost":
            if operation == "update" or parsed["uri"] in self._active:
                return self._repost_update(index, parsed, regression)
            return self._repost(index, parsed, regression)
        return self._post(index, parsed, regression)

    def _parse(self, event: Mapping[str, Any]) -> dict[str, Any]:
        commit = event.get("commit") if isinstance(event.get("commit"), Mapping) else {}
        record = _first(event, "record")
        if not isinstance(record, Mapping):
            record = _first(commit, "record") if isinstance(_first(commit, "record"), Mapping) else {}
        repo = _first(event, "repo", "account", "did", "author") or _first(commit, "repo") or ""
        collection = _first(event, "collection") or _first(commit, "collection") or ""
        operation = _first(event, "operation")
        if operation is None:
            operation = _first(commit, "operation")
        if operation is None:
            operation = _first(event, "kind") or ""
        operation = str(operation).casefold()
        if operation == "repost":
            operation = "create"
        uri = _first(event, "uri") or _first(commit, "uri")
        rkey = _first(event, "rkey") or _first(commit, "rkey")
        if not uri and repo and collection and rkey:
            uri = f"at://{repo}/{collection}/{rkey}"
        time_value = _first(event, "time_us")
        if time_value is None:
            time_value = _first(commit, "time_us")
        if time_value is None:
            raise ValueError("event requires integer time_us")
        if isinstance(time_value, bool) or not isinstance(time_value, int):
            raise ValueError("event time_us must be an integer, not bool/float/string")
        time_us = time_value
        decision_clock = _first(event, "decision_clock")
        if decision_clock is None:
            decision_clock = _first(commit, "decision_clock")
        explicit_decision_clock = decision_clock is not None
        decision_clock_domain = _first(event, "decision_clock_domain", "clock_domain")
        if decision_clock_domain is None:
            decision_clock_domain = _first(commit, "decision_clock_domain", "clock_domain")
        if explicit_decision_clock and decision_clock_domain is None:
            raise ValueError("decision_clock requires explicit decision_clock_domain")
        if decision_clock is None:
            decision_clock = _first(event, "received_monotonic_ns", "observed_ns")
        if decision_clock is None:
            decision_clock = _first(commit, "received_monotonic_ns", "observed_ns")
            if decision_clock is not None and decision_clock_domain is None:
                decision_clock_domain = CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS
        if decision_clock is None and (
            _first(event, "cursor", "seq") is not None
            or _first(commit, "cursor", "seq") is not None
        ):
            raise ValueError(
                "cursor-bearing event requires captured local received_monotonic_ns decision clock"
            )
        if decision_clock is None:
            # Keep direct synthetic/reproduction callers working while making
            # the fallback explicit in every emitted row.  Replay captures use
            # the local monotonic clock and never take this path.
            decision_clock = time_us
            decision_clock_domain = decision_clock_domain or CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US
        if isinstance(decision_clock, bool) or not isinstance(decision_clock, int):
            raise ValueError("event decision_clock must be an integer, not bool/float/string")
        decision_clock_domain = str(decision_clock_domain or CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS)
        if decision_clock_domain not in _CLOCK_DOMAINS:
            raise ValueError(f"unsupported decision clock domain: {decision_clock_domain}")
        subject = _first(event, "subject") or _first(record, "subject")
        if not isinstance(subject, Mapping):
            subject = {}
        embed = _first(event, "embed") or _first(record, "embed")
        target_uri = _first(event, "target_uri", "quote_uri") or _first(subject, "uri")
        target_cid = _first(event, "target_cid", "quote_cid") or _first(subject, "cid")
        if not target_uri and isinstance(embed, Mapping):
            embedded_record = embed.get("record")
            if isinstance(embedded_record, Mapping):
                target_uri = _first(embedded_record, "uri")
                target_cid = target_cid or _first(embedded_record, "cid")
        if not target_uri:
            target_uri, embedded_cid = _embedded_target(embed)
            target_cid = target_cid or embedded_cid
        if not collection:
            has_text = _first(event, "text")
            if has_text is None:
                has_text = _first(record, "text")
            collection = "app.bsky.feed.repost" if subject and not has_text else "app.bsky.feed.post"
        text = _first(event, "text")
        if text is None:
            text = _first(record, "text") or ""
        langs = _first(event, "langs")
        if langs is None:
            langs = _first(record, "langs") or ()
        if isinstance(langs, str):
            langs = (langs,)
        langs = tuple(str(lang).casefold() for lang in langs) if isinstance(langs, (list, tuple, set)) else ()
        urls: set[str] = set()
        urls.update(_deep_urls(_first(event, "urls") or ()))
        urls.update(_deep_urls(text))
        urls.update(_deep_urls(_first(event, "facets") or _first(record, "facets") or ()))
        urls.update(_deep_urls(embed or ()))
        urls.update(_deep_urls(_first(record, "recordWithMedia") or ()))
        cid = _first(event, "cid") or _first(commit, "cid") or _first(record, "cid")
        return {
            "time_us": time_us,
            "decision_clock": decision_clock,
            "decision_clock_domain": decision_clock_domain,
            "operation": operation,
            "collection": str(collection),
            "uri": str(uri) if uri else "",
            "cid": str(cid) if cid is not None else None,
            "account": str(repo),
            "text": str(text or ""),
            "langs": langs,
            "target_uri": str(target_uri) if target_uri else None,
            "target_cid": str(target_cid) if target_cid is not None else None,
            "urls": tuple(sorted(urls)),
            "quote": bool(target_uri and collection == "app.bsky.feed.post"),
        }

    def _fingerprint(self, parsed: Mapping[str, Any], original: Mapping[str, Any]) -> str:
        # A stable event key is preferred when supplied by the collector.  The
        # fallback includes the operation payload so update/delete commits on a
        # URI remain distinguishable while an exact replay is idempotent.
        supplied = _first(original, "event_id", "id")
        if supplied:
            return f"id|{supplied}"
        commit = original.get("commit") if isinstance(original.get("commit"), Mapping) else {}
        cursor = _first(original, "cursor", "seq")
        if cursor is None:
            cursor = _first(commit, "cursor", "seq")
        revision = _first(original, "rev")
        if revision is None:
            revision = _first(commit, "rev")
        fields = (
            parsed["time_us"],
            parsed["operation"],
            parsed["collection"],
            parsed["uri"],
            parsed["cid"],
            parsed["account"],
            parsed["target_uri"],
            parsed["target_cid"],
            parsed["text"],
            parsed["langs"],
            parsed["urls"],
            cursor,
            revision,
        )
        return repr(fields)

    def _reject(self, index: int, parsed: Mapping[str, Any], reason: str, regression: bool) -> None:
        row = self._base_row(index, parsed, None, "rejected", reason, regression)
        self._audit.append(MappingProxyType(copy.deepcopy(row)))
        return None

    def _delete(self, index: int, parsed: Mapping[str, Any], regression: bool) -> dict[str, Any] | None:
        uri = parsed["uri"]
        record = self._active.pop(uri, None)
        if record is None:
            return self._reject(index, parsed, "delete_unknown_record", regression)
        record.active = False
        self._remove_indexes(record)
        cluster = self._clusters[record.cluster_id]
        cluster.records.pop(uri, None)
        cluster.refresh_tokens()
        self._rebuild_indexes()
        row = self._base_row(index, parsed, record.cluster_id, "delete", "active_record_deleted", regression)
        row["eligible"] = self._eligible(cluster, parsed["decision_clock"])
        self._record(row, cluster, activity=False)
        return row

    def _repost(self, index: int, parsed: Mapping[str, Any], regression: bool) -> dict[str, Any] | None:
        target_uri = parsed["target_uri"]
        if not target_uri:
            return self._reject(index, parsed, "repost_missing_target", regression)
        target = self._active.get(target_uri)
        if target is None or target_uri not in self._observed_originals:
            return self._reject(index, parsed, "repost_target_not_observed_or_active", regression)
        if parsed["target_cid"] and target.cid and parsed["target_cid"] != target.cid:
            return self._reject(index, parsed, "repost_target_cid_mismatch", regression)
        if not target.cid or not parsed["target_cid"]:
            return self._reject(index, parsed, "repost_target_cid_unresolved", regression)
        # Repost URI is an activity record, but it does not become an original
        # text record or add lexical anchors.
        cluster = self._clusters[target.cluster_id]
        account = parsed["account"] or "unknown-account"
        row = self._base_row(index, parsed, cluster.cluster_id, "repost", "native_repost_target", regression)
        cluster.last_time_us = max(cluster.last_time_us, parsed["time_us"])
        cluster.last_decision_clock = max(cluster.last_decision_clock, parsed["decision_clock"])
        cluster.accounts.add(account)
        row["eligible"] = self._eligible(cluster, parsed["decision_clock"], extra_account=account)
        row["activity"] = {"counts_as_original": False, "counts_as_repost": True}
        self._record(row, cluster, activity=True, activity_kind="repost", account=account)
        self._active[parsed["uri"]] = _Record(
            uri=parsed["uri"], cid=parsed["cid"], account=account, cluster_id=cluster.cluster_id,
            text="", normalized_text="", normalized_text_hash=None, urls=(), tokens=(),
            target_uri=target_uri, target_cid=parsed["target_cid"], active=True,
            event_index=index, time_us=parsed["time_us"], decision_clock=parsed["decision_clock"],
            decision_clock_domain=parsed["decision_clock_domain"],
        )
        return row

    def _repost_update(self, index: int, parsed: Mapping[str, Any], regression: bool) -> dict[str, Any] | None:
        """Replace a repost commit's active metadata without a second activity."""

        old = self._active.get(parsed["uri"])
        if old is None:
            return self._reject(index, parsed, "update_unknown_repost", regression)
        if old.target_uri is None:
            return self._reject(index, parsed, "repost_uri_conflicts_with_original", regression)
        target_uri = parsed["target_uri"] or old.target_uri
        target = self._active.get(target_uri)
        target_cid = parsed["target_cid"] or old.target_cid
        if target is None or target_uri not in self._observed_originals:
            return self._reject(index, parsed, "repost_target_not_observed_or_active", regression)
        if not target.cid or not target_cid or target.cid != target_cid:
            return self._reject(index, parsed, "repost_target_cid_unresolved", regression)
        cluster = self._clusters[old.cluster_id]
        old.cid = parsed["cid"] or old.cid
        old.account = parsed["account"] or old.account
        old.target_uri = target_uri
        old.target_cid = target_cid
        cluster.last_time_us = max(cluster.last_time_us, parsed["time_us"])
        cluster.last_decision_clock = max(cluster.last_decision_clock, parsed["decision_clock"])
        row = self._base_row(index, parsed, cluster.cluster_id, "update", "active_repost_metadata_replaced", regression)
        row["eligible"] = self._eligible(cluster, parsed["decision_clock"])
        row["activity"] = {"counts_as_original": False, "counts_as_repost": False}
        self._record(row, cluster, activity=False)
        return row

    def _post(self, index: int, parsed: Mapping[str, Any], regression: bool) -> dict[str, Any] | None:
        uri = parsed["uri"]
        if not uri:
            return self._reject(index, parsed, "post_missing_uri", regression)
        normalized = normalize_text(parsed["text"])
        text_hash = _hash_text(normalized)
        tokens = _tokenize(normalized)
        if parsed["operation"] == "create" and uri in self._active:
            return self._update(
                index, parsed, normalized, text_hash, tokens, regression,
                reason="active_create_metadata_replaced",
            )
        if parsed["operation"] == "create" and "en" not in parsed["langs"]:
            return self._reject(index, parsed, "original_not_declared_english", regression)
        if parsed["operation"] == "update":
            return self._update(index, parsed, normalized, text_hash, tokens, regression)

        account = parsed["account"] or "unknown-account"
        strong_clusters: set[str] = set()
        anchor_names: list[str] = []
        anchor_guards: list[str] = []
        quote_context: dict[str, Any] | None = None
        target = None
        if parsed["target_uri"]:
            target = self._active.get(parsed["target_uri"])
            target_clock_is_causal = (
                target is not None
                and (
                    parsed["decision_clock_domain"] != CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS
                    or target.decision_clock <= parsed["decision_clock"]
                )
            )
            if target is not None and parsed["target_uri"] in self._observed_originals and target_clock_is_causal and (not parsed["target_cid"] or parsed["target_cid"] == target.cid):
                strong_clusters.add(target.cluster_id)
                anchor_names.append("observed_quote_target")
                quote_context = self._quote_context_snapshot(target, index, parsed)
            elif target is not None:
                anchor_guards.append(
                    "quote_target_clock_after_assignment"
                    if target.decision_clock > parsed["decision_clock"]
                    else "quote_target_cid_mismatch"
                )
            else:
                anchor_guards.append("quote_target_not_observed_or_active")
        if text_hash and informative_exact_text(
            normalized, min_tokens=self.config.min_exact_text_tokens
        ):
            text_matches = {
                cluster_id
                for cluster_id in self._text_index.get(text_hash, set())
                if any(record.active and record.normalized_text_hash == text_hash and record.account != account
                       for record in self._clusters[cluster_id].records.values())
            }
            if text_matches:
                strong_clusters.update(text_matches)
                anchor_names.append("exact_text")
        elif text_hash:
            anchor_guards.append("exact_text_insufficient_information")
        for url in parsed["urls"]:
            if not is_specific_url(url):
                anchor_guards.append("broad_url")
                continue
            url_matches = self._url_index.get(url, set())
            if url_matches:
                strong_clusters.update(url_matches)
                anchor_names.append("canonical_url")

        if len(strong_clusters) > 1:
            cluster = self._new_cluster(
                index, parsed["time_us"], uri, parsed["decision_clock"], parsed["decision_clock_domain"]
            )
            reason = "anchor_conflict_isolated:" + ",".join(sorted(strong_clusters))
        elif strong_clusters:
            cluster = self._clusters[sorted(strong_clusters)[0]]
            reason = "+".join(dict.fromkeys(anchor_names))
        else:
            cluster, reason = self._lexical_or_new(index, parsed, normalized, tokens)

        record = _Record(
            uri=uri,
            cid=parsed["cid"],
            account=account,
            cluster_id=cluster.cluster_id,
            text=parsed["text"],
            normalized_text=normalized,
            normalized_text_hash=text_hash,
            urls=tuple(parsed["urls"]),
            tokens=tokens,
            target_uri=parsed["target_uri"],
            target_cid=parsed["target_cid"],
            quote=parsed["quote"],
            event_index=index,
            time_us=parsed["time_us"],
            decision_clock=parsed["decision_clock"],
            decision_clock_domain=parsed["decision_clock_domain"],
        )
        self._active[uri] = record
        self._observed_originals[uri] = record
        cluster.records[uri] = record
        cluster.refresh_tokens()
        self._add_indexes(record)
        cluster.accounts.add(account)
        cluster.last_time_us = max(cluster.last_time_us, parsed["time_us"])
        cluster.last_decision_clock = max(cluster.last_decision_clock, parsed["decision_clock"])
        row = self._base_row(index, parsed, cluster.cluster_id, "create", reason, regression)
        row["eligible"] = self._eligible(cluster, parsed["decision_clock"], extra_account=account)
        row["activity"] = {"counts_as_original": True, "counts_as_repost": False}
        if anchor_guards:
            row["anchor_guards"] = tuple(sorted(set(anchor_guards)))
        if quote_context is not None:
            row["quote_context"] = quote_context
        self._record(row, cluster, activity=True, activity_kind="create", account=account, observation=True)
        return row

    @staticmethod
    def _quote_context_snapshot(
        target: _Record, assignment_index: int, parsed: Mapping[str, Any]
    ) -> dict[str, Any]:
        """Capture only the target version already observed at assignment time."""

        return {
            "text": target.text,
            "urls": tuple(target.urls),
            "time_us": target.time_us,
            "decision_clock": target.decision_clock,
            "decision_clock_domain": target.decision_clock_domain,
            "provenance": {
                "source": "causal_active_record",
                "target_event_index": target.event_index,
                "assignment_event_index": assignment_index,
                "target_uri": target.uri,
                "target_cid": target.cid,
                "target_observed_before_assignment": target.event_index < assignment_index,
                "assignment_decision_clock": parsed["decision_clock"],
                "assignment_decision_clock_domain": parsed["decision_clock_domain"],
                "future_hydration": False,
            },
        }

    def _update(
        self,
        index: int,
        parsed: Mapping[str, Any],
        normalized: str,
        text_hash: str | None,
        tokens: tuple[str, ...],
        regression: bool,
        *,
        reason: str = "active_metadata_replaced",
    ) -> dict[str, Any] | None:
        old = self._active.get(parsed["uri"])
        if old is None:
            return self._reject(index, parsed, "update_unknown_record", regression)
        self._remove_indexes(old)
        old.cid = parsed["cid"]
        if parsed["account"]:
            old.account = parsed["account"]
        old.text = parsed["text"]
        old.normalized_text = normalized
        old.normalized_text_hash = text_hash
        old.urls = tuple(parsed["urls"])
        old.tokens = tokens
        old.target_uri = parsed["target_uri"]
        old.target_cid = parsed["target_cid"]
        old.quote = parsed["quote"]
        old.event_index = index
        old.time_us = parsed["time_us"]
        old.decision_clock = parsed["decision_clock"]
        old.decision_clock_domain = parsed["decision_clock_domain"]
        self._add_indexes(old)
        self._rebuild_indexes()
        cluster = self._clusters[old.cluster_id]
        cluster.refresh_tokens()
        cluster.last_time_us = max(cluster.last_time_us, parsed["time_us"])
        cluster.last_decision_clock = max(cluster.last_decision_clock, parsed["decision_clock"])
        row = self._base_row(index, parsed, cluster.cluster_id, "update", reason, regression)
        row["eligible"] = self._eligible(cluster, parsed["decision_clock"])
        row["activity"] = {"counts_as_original": False, "counts_as_repost": False}
        self._record(row, cluster, activity=False)
        return row

    def _lexical_or_new(
        self,
        index: int,
        parsed: Mapping[str, Any],
        normalized: str,
        tokens: tuple[str, ...],
    ) -> tuple[_Cluster, str]:
        if not informative_exact_text(
            normalized, min_tokens=self.config.min_exact_text_tokens
        ):
            cluster = self._new_cluster(
                index,
                parsed["time_us"],
                parsed["uri"],
                parsed["decision_clock"],
                parsed["decision_clock_domain"],
            )
            return cluster, "new_cluster_low_information_guard"
        weights = {token: _token_weight(token) for token in tokens}
        candidate_ids: set[str] = set()
        shared = [token for token in tokens if token in self._token_index]
        informative = [token for token in shared if not token.startswith(("#", "$"))]
        tags = [token for token in shared if token.startswith(("#", "$"))]
        if len(informative) >= 2 or tags:
            for token in shared:
                candidate_ids.update(self._token_index[token])
        cutoff = parsed["decision_clock"] - self._window_ticks()
        candidates = [
            self._clusters[cluster_id]
            for cluster_id in candidate_ids
            if cluster_id in self._clusters and self._clusters[cluster_id].last_decision_clock >= cutoff
        ]
        candidates.sort(key=lambda item: (-item.last_decision_clock, item.cluster_id))
        candidates = candidates[: self.config.max_candidates]
        scored = [
            (_weighted_jaccard(weights, candidate.token_weights), candidate)
            for candidate in candidates
        ]
        scored = [item for item in scored if item[0] >= self.config.threshold]
        if scored:
            scored.sort(key=lambda item: (-item[0], -item[1].last_decision_clock, item[1].cluster_id))
            score, cluster = scored[0]
            return cluster, f"lexical_jaccard:{score:.6f}"
        cluster = self._new_cluster(
            index,
            parsed["time_us"],
            parsed["uri"],
            parsed["decision_clock"],
            parsed["decision_clock_domain"],
        )
        return cluster, "new_cluster_no_strong_anchor"

    def _new_cluster(
        self,
        index: int,
        time_us: int,
        uri: str,
        decision_clock: int,
        decision_clock_domain: str,
    ) -> _Cluster:
        seed = f"lab002-dev-cluster-v1|{uri}|{index}".encode("utf-8")
        cluster_id = hashlib.sha256(seed).hexdigest()[:20]
        cluster = _Cluster(
            cluster_id,
            index,
            time_us,
            time_us,
            decision_clock,
            decision_clock,
            decision_clock_domain,
        )
        self._clusters[cluster_id] = cluster
        return cluster

    def _add_indexes(self, record: _Record) -> None:
        if record.normalized_text_hash:
            self._text_index[record.normalized_text_hash].add(record.cluster_id)
        for url in record.urls:
            if is_specific_url(url):
                self._url_index[url].add(record.cluster_id)
        if record.target_uri:
            self._target_index[record.target_uri].add(record.cluster_id)
        for token in record.tokens:
            self._token_index[token].add(record.cluster_id)

    def _remove_indexes(self, record: _Record) -> None:
        def discard(mapping: dict[str, set[str]], key: str) -> None:
            values = mapping.get(key)
            if values is not None:
                values.discard(record.cluster_id)
                if not values:
                    mapping.pop(key, None)

        if record.normalized_text_hash:
            discard(self._text_index, record.normalized_text_hash)
        for url in record.urls:
            if is_specific_url(url):
                discard(self._url_index, url)
        if record.target_uri:
            discard(self._target_index, record.target_uri)
        for token in record.tokens:
            discard(self._token_index, token)

    def _rebuild_indexes(self) -> None:
        """Repair anchor indexes after metadata replacement or tombstoning."""

        self._text_index = defaultdict(set)
        self._url_index = defaultdict(set)
        self._target_index = defaultdict(set)
        self._token_index = defaultdict(set)
        for record in self._active.values():
            if record.active:
                self._add_indexes(record)

    def _window_ticks(self) -> int:
        if self._clock_domain == CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS:
            return self.config.window_seconds * 1_000_000_000
        return self.config.window_seconds * 1_000_000

    def _eligible(self, cluster: _Cluster, decision_clock: int, *, extra_account: str | None = None) -> bool:
        accounts = {extra_account} if extra_account else set()
        cutoff = decision_clock - self._window_ticks()
        for activity in cluster.activity:
            if activity["kind"] in {"create", "repost"} and cutoff <= activity["decision_clock"] <= decision_clock:
                accounts.add(activity["account"])
        return len(accounts) >= 2

    def _base_row(self, index: int, parsed: Mapping[str, Any], cluster_id: str | None, kind: str, reason: str, regression: bool) -> dict[str, Any]:
        normalized = normalize_text(parsed.get("text", ""))
        return {
            "event_index": index,
            "time_us": parsed["time_us"],
            "decision_clock": parsed["decision_clock"],
            "decision_clock_domain": parsed["decision_clock_domain"],
            "received_monotonic_ns": (
                parsed["decision_clock"]
                if parsed["decision_clock_domain"] == CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS
                else None
            ),
            "uri": parsed["uri"],
            "cid": parsed["cid"],
            "account": parsed["account"],
            "cluster_id": cluster_id,
            "kind": kind,
            "reason": reason,
            "normalized_text_hash": _hash_text(normalized),
            "urls": tuple(parsed.get("urls", ())),
            "specific_urls": tuple(
                url for url in parsed.get("urls", ()) if is_specific_url(url)
            ),
            "broad_urls": tuple(
                url for url in parsed.get("urls", ()) if not is_specific_url(url)
            ),
            "tokens": _tokenize(normalized),
            "time_regression": regression,
            "decision_clock_regression": bool(parsed.get("decision_clock_regression", False)),
            "accepted": kind != "rejected",
            "duplicate": False,
            "eligible": False,
        }

    def _record(self, row: dict[str, Any], cluster: _Cluster, *, activity: bool, activity_kind: str | None = None, account: str | None = None, observation: bool = False) -> dict[str, Any]:
        frozen = MappingProxyType(copy.deepcopy(row))
        self._history.append(frozen)
        self._audit.append(frozen)
        if observation:
            cluster.observations.append(copy.deepcopy(row))
        if activity:
            cluster.activity.append(
                {
                    "event_index": row["event_index"],
                    "time_us": row["time_us"],
                    "decision_clock": row["decision_clock"],
                    "decision_clock_domain": row["decision_clock_domain"],
                    "kind": activity_kind or row["kind"],
                    "account": account or row["account"],
                    "uri": row["uri"],
                }
            )
        return row

    def cluster_summaries(self) -> tuple[dict[str, Any], ...]:
        summaries: list[dict[str, Any]] = []
        for cluster in sorted(self._clusters.values(), key=lambda item: item.cluster_id):
            latest_time = max((entry["time_us"] for entry in cluster.activity), default=cluster.last_time_us)
            latest_clock = max((entry["decision_clock"] for entry in cluster.activity), default=cluster.last_decision_clock)
            cutoff = latest_clock - self._window_ticks()
            window_accounts = {
                entry["account"]
                for entry in cluster.activity
                if entry["kind"] in {"create", "repost"} and cutoff <= entry["decision_clock"] <= latest_clock
            }
            domains = {
                (url.split("/", 3)[2] if "/" in url else url)
                for record in cluster.records.values()
                for url in record.urls
            }
            summaries.append({
                "cluster_id": cluster.cluster_id,
                "first_event_index": cluster.first_event_index,
                "first_time_us": cluster.first_time_us,
                "last_time_us": cluster.last_time_us,
                "first_decision_clock": cluster.first_decision_clock,
                "last_decision_clock": cluster.last_decision_clock,
                "decision_clock_domain": cluster.decision_clock_domain,
                "active_record_count": len(cluster.records),
                "original_observation_count": len(cluster.observations),
                "activity_count": len(cluster.activity),
                "original_post_count": sum(entry["kind"] == "create" for entry in cluster.activity),
                "repost_count": sum(entry["kind"] == "repost" for entry in cluster.activity),
                "accounts": tuple(sorted({entry["account"] for entry in cluster.activity})),
                "unique_account_count": len({entry["account"] for entry in cluster.activity}),
                "window_account_count": len(window_accounts),
                "unique_external_domain_count": len(domains),
                "eligible": self._eligible(cluster, latest_clock),
            })
        return tuple(summaries)

    def active_records(self) -> tuple[dict[str, Any], ...]:
        return tuple(self._record_view(record) for record in sorted(self._active.values(), key=lambda item: item.uri) if record.active)

    def original_observations(self, cluster_id: str | None = None) -> tuple[dict[str, Any], ...]:
        rows = [row for cluster in self._clusters.values() for row in cluster.observations if cluster_id is None or cluster.cluster_id == cluster_id]
        return tuple(copy.deepcopy(row) for row in sorted(rows, key=lambda item: item["event_index"]))

    def activities(self, cluster_id: str | None = None) -> tuple[dict[str, Any], ...]:
        values = [entry for cluster in self._clusters.values() if cluster_id is None or cluster.cluster_id == cluster_id for entry in cluster.activity]
        return tuple(copy.deepcopy(entry) for entry in sorted(values, key=lambda item: item["event_index"]))

    @staticmethod
    def _record_view(record: _Record) -> dict[str, Any]:
        return {
            "uri": record.uri,
            "cid": record.cid,
            "account": record.account,
            "cluster_id": record.cluster_id,
            "text": record.text,
            "normalized_text": record.normalized_text,
            "normalized_text_hash": record.normalized_text_hash,
            "urls": tuple(record.urls),
            "tokens": tuple(record.tokens),
            "target_uri": record.target_uri,
            "target_cid": record.target_cid,
            "quote": record.quote,
            "event_index": record.event_index,
            "time_us": record.time_us,
            "decision_clock": record.decision_clock,
            "decision_clock_domain": record.decision_clock_domain,
            "active": record.active,
        }


__all__ = [
    "ClusterConfig",
    "Clusterer",
    "DEFAULT_LEXICAL_THRESHOLD",
    "DEFAULT_MAX_CANDIDATES",
    "DEFAULT_MIN_EXACT_TEXT_TOKENS",
    "DEFAULT_WINDOW_SECONDS",
    "CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US",
    "CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS",
    "informative_exact_text",
    "is_specific_url",
    "normalize_text",
    "normalize_url",
]
