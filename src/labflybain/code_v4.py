"""Untuned round-1 Code lift baseline; all features are computed causally."""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Mapping
from urllib.parse import unquote, urlsplit

from .gdelt_probe import ISSUERS

STOPWORDS = frozenset("a an and are as at be been being by for from has have in into is it its of on or that the their this to was were will with www http https com html htm news index article articles story stories stock stocks share shares quote quotes market markets".split())
RAW_KEYS = {"record_id", "observed_at_utc", "source", "title", "url", "text"}


def _utc(value: str) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("timestamp_invalid")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def _canonical(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def _sequence(raw: Mapping[str, Any]) -> tuple[str, ...]:
    text = unicodedata.normalize("NFKC", html.unescape(raw["title"]) + " " + unquote(urlsplit(raw["url"]).path)).casefold()
    return tuple(t for t in re.findall(r"[a-z][a-z0-9]{2,}", text)
                 if t not in STOPWORDS and not re.fullmatch(r"[a-f0-9]{16,}", t))


def _source(value: str) -> str:
    try:
        host = (urlsplit(value if "://" in value else "https://" + value).hostname or "").lower().rstrip(".")
        if host.startswith("www."):
            host = host[4:]
        return host.encode("idna").decode("ascii") if host else ""
    except (ValueError, UnicodeError):
        return ""


def _companies(raw: Mapping[str, Any]) -> tuple[str, ...]:
    text = _canonical(html.unescape(raw["title"]) + " " + unquote(urlsplit(raw["url"]).path))
    return tuple(str(meta["legal_name"]) for meta in ISSUERS.values()
                 if any(re.search(r"(?<![a-z0-9])" + re.escape(_canonical(alias)) + r"(?![a-z0-9])", text)
                        for alias in meta["legal"] + meta["brand"]))


@dataclass(frozen=True)
class CodeV4Config:
    cluster_threshold: float = 0.5
    family: str = "lift"
    signal_threshold: float = 2.0
    watch_ratio: float = 0.5

    def __post_init__(self) -> None:
        if self.family != "lift" or self.cluster_threshold not in (.3, .5, .7) or self.signal_threshold not in (1., 2., 4.) or self.watch_ratio != .5:
            raise ValueError("unsupported_lift_config")


@dataclass
class _Article:
    raw: dict[str, Any]
    tick: int
    fingerprint: str
    source: str
    companies: tuple[str, ...]


@dataclass
class _Cluster:
    ident: str
    creation_tokens: frozenset[str]
    articles: list[_Article] = field(default_factory=list)
    terms: Counter = field(default_factory=Counter)
    n_history: list[int] = field(default_factory=list)


class CodeV4:
    def __init__(self, config: CodeV4Config | None = None) -> None:
        self.config = config or CodeV4Config()
        self._clusters: list[_Cluster] = []
        self._seen: set[str] = set()
        self._emitted: dict[str, dict] = {}
        self._tick = -1
        self._previous_time: str | None = None
        self._pending_time: str | None = None
        self._pending: list[dict] = []
        self.last_candidate_count = 0
        self.last_omitted_count = 0

    def process_tick(self, chunk: Mapping[str, Any]) -> dict[str, Any]:
        if set(chunk) != {"tick_id", "observed_at_utc", "final_chunk", "records"}:
            raise ValueError("chunk_shape_invalid")
        stamp = chunk["observed_at_utc"]
        _utc(stamp)
        if chunk["tick_id"] != stamp or type(chunk["final_chunk"]) is not bool or not isinstance(chunk["records"], list):
            raise ValueError("chunk_invalid")
        if self._previous_time and stamp <= self._previous_time:
            raise ValueError("tick_order_invalid")
        if self._pending_time and self._pending_time != stamp:
            raise ValueError("unfinished_tick")
        pending_ids = {r["record_id"] for r in self._pending}
        for raw in chunk["records"]:
            if set(raw) != RAW_KEYS or raw["text"] is not None or any(not isinstance(raw[k], str) for k in RAW_KEYS - {"text"}):
                raise ValueError("record_shape_invalid")
            if not re.fullmatch(r"[a-f0-9]{64}", raw["record_id"]):
                raise ValueError("record_id_invalid")
            if _utc(raw["observed_at_utc"]) > _utc(stamp):
                raise ValueError("future_record")
            if raw["record_id"] in self._seen or raw["record_id"] in pending_ids:
                raise ValueError("duplicate_record_id")
            pending_ids.add(raw["record_id"])
        self._pending_time = stamp
        self._pending.extend(dict(raw) for raw in chunk["records"])
        if not chunk["final_chunk"]:
            return {"private_state": self._private_state(), "discoveries": []}
        self._tick += 1
        for raw in self._pending:
            self._ingest(raw)
        self._pending, self._pending_time = [], None
        self._previous_time = stamp
        candidates = []
        for cluster in self._clusters:
            selected = [a for a in cluster.articles if a.tick >= self._tick - 3]
            representatives: dict[str, _Article] = {}
            for article in selected:
                old = representatives.get(article.fingerprint)
                if old is None or self._order(article) < self._order(old):
                    representatives[article.fingerprint] = article
            n = len(representatives)
            s = len({a.source for a in selected if a.source})
            history = cluster.n_history[max(0, self._tick - 8):self._tick]
            baseline = sum(history) / len(history) if history else 0.
            cluster.n_history.append(n)
            score = n / (baseline + 1.) * min(s, 4)
            if not cluster.creation_tokens or n == 0 or score < self.config.signal_threshold * self.config.watch_ratio:
                continue
            evidence = sorted(representatives.values(), key=lambda a: (-_utc(a.raw["observed_at_utc"]).timestamp(), a.raw["record_id"]))[:64]
            evidence.sort(key=self._order)
            ids = [a.raw["record_id"] for a in evidence]
            state = "SIGNAL" if score >= self.config.signal_threshold else "WATCH"
            previous = self._emitted.get(cluster.ident)
            if previous and state == previous["state"] and not (set(ids) - previous["evidence"]):
                continue
            if previous and previous["state"] == "SIGNAL" and state == "WATCH":
                continue
            terms = sorted(cluster.terms, key=lambda t: (-cluster.terms[t], t))[:6]
            companies = [name for a in evidence for name in a.companies]
            item = {"state": state, "discovery_id": cluster.ident, "label": "emerging lexical relation",
                    "entities": list(dict.fromkeys(e[:128] for e in companies + terms))[:16],
                    "relation": ("co-occurrence: " + ", ".join(terms))[:1024], "evidence_record_ids": ids,
                    "confidence": min(1., score / self.config.signal_threshold / 2.),
                    "first_detected_at_utc": previous["first"] if previous else stamp}
            candidates.append(item)
        candidates.sort(key=lambda i: (-i["confidence"], i["discovery_id"]))
        output = []
        for item in candidates[:32]:
            if len(json.dumps(output + [item], ensure_ascii=False, separators=(",", ":")).encode("utf-8")) + 1 > 32000:
                break
            output.append(item)
        for item in output:
            self._emitted[item["discovery_id"]] = {"first": item["first_detected_at_utc"], "state": item["state"], "evidence": set(item["evidence_record_ids"])}
        self.last_candidate_count = len(candidates)
        self.last_omitted_count = len(candidates) - len(output)
        return {"private_state": self._private_state(), "discoveries": output}

    @staticmethod
    def _order(article: _Article) -> tuple[str, str]:
        return article.raw["observed_at_utc"], article.raw["record_id"]

    def _ingest(self, raw: dict[str, Any]) -> None:
        sequence = _sequence(raw)
        tokens = frozenset(sequence)
        best = None
        best_similarity = -1.
        for cluster in self._clusters:
            similarity = len(tokens & cluster.creation_tokens) / len(tokens | cluster.creation_tokens) if tokens | cluster.creation_tokens else 0.
            if tokens and similarity >= self.config.cluster_threshold and similarity > best_similarity:
                best, best_similarity = cluster, similarity
        if best is None:
            best = _Cluster(hashlib.sha256(("code|" + raw["record_id"]).encode()).hexdigest(), tokens, n_history=[0] * self._tick)
            self._clusters.append(best)
        companies = _companies(raw)
        terms = set(sequence) | {a + " " + b for a, b in zip(sequence, sequence[1:])} | set(companies)
        best.terms.update(terms)
        fingerprint = hashlib.sha256((_canonical(raw["title"]) or raw["url"]).encode()).hexdigest()
        best.articles.append(_Article(raw, self._tick, fingerprint, _source(raw["source"]), companies))
        self._seen.add(raw["record_id"])

    def _private_state(self) -> str:
        # State lives in this fresh process; this is a diagnostic, not a replay checkpoint.
        return json.dumps({"tick_index": self._tick, "clusters": len(self._clusters), "records": len(self._seen), "pending_records": len(self._pending)}, separators=(",", ":"))
