"""Deterministic S10 audit sampling and estimators; labels never enter clustering.

No source content belongs in a committed report. Packets/maps live externally.
Sampling covers original-original pairs, not inflated copies of native reposts.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import itertools
import math


def _text_hash(document: dict):
    return document.get("text_hash", document.get("normalized_text_hash"))


def _urls(document: dict):
    values = document.get("urls", ())
    return tuple(str(value) for value in values or ())


def rank_id(seed: str, value: str) -> str:
    return hashlib.sha256((seed + "\0" + value).encode("utf-8")).hexdigest()


def select(items, seed: str, limit: int, key):
    if limit < 0:
        raise ValueError("negative sample limit")
    return sorted(items, key=lambda item: (rank_id(seed, key(item)), key(item)))[:limit]


def pair_stratum(a: dict, b: dict) -> str:
    if _text_hash(a) and _text_hash(a) == _text_hash(b):
        return "exact"
    if set(_urls(a)) & set(_urls(b)):
        return "url"
    return "other"


def causal_quote_context(document: dict) -> dict | None:
    """Return a blind-safe quote snapshot only when its causal proof is valid.

    The source document may retain URI/CID and other audit-only provenance, but
    the returned view contains the target content and clocks needed to judge the
    relationship.  Invalid or future-hydrated context is fail-closed and is
    omitted from the packet.
    """

    context = document.get("quote_context")
    if not isinstance(context, dict):
        return None
    provenance = context.get("provenance")
    if not isinstance(provenance, dict):
        return None
    target_event_index = provenance.get("target_event_index")
    assignment_event_index = provenance.get("assignment_event_index")
    target_clock = context.get("decision_clock")
    assignment_clock = provenance.get("assignment_decision_clock")
    if (
        isinstance(target_event_index, bool)
        or not isinstance(target_event_index, int)
        or isinstance(assignment_event_index, bool)
        or not isinstance(assignment_event_index, int)
        or target_event_index >= assignment_event_index
        or provenance.get("target_observed_before_assignment") is not True
        or provenance.get("future_hydration") is not False
        or isinstance(target_clock, bool)
        or not isinstance(target_clock, int)
        or isinstance(assignment_clock, bool)
        or not isinstance(assignment_clock, int)
    ):
        return None
    target_time_us = context.get("time_us")
    if isinstance(target_time_us, bool) or not isinstance(target_time_us, int):
        return None
    domain = context.get("decision_clock_domain")
    assignment_domain = provenance.get("assignment_decision_clock_domain")
    if not isinstance(domain, str) or not domain or domain != assignment_domain:
        return None
    if domain == "received_monotonic_ns" and target_clock > assignment_clock:
        return None
    text = context.get("text")
    if not isinstance(text, str):
        return None
    return {
        "text": text,
        "urls": list(_urls(context)),
        "time_us": target_time_us,
        "decision_clock": target_clock,
        "decision_clock_domain": domain,
        "provenance": {
            "source": "causal_active_record",
            "target_event_index": target_event_index,
            "assignment_event_index": assignment_event_index,
            "target_observed_before_assignment": True,
            "future_hydration": False,
        },
    }


def blind_document_view(document: dict) -> dict:
    """Project a document to fields relevant to an independent blind judge."""

    view = {
        "text": str(document.get("text", "")),
        "urls": list(_urls(document)),
        "time_us": document.get("time_us"),
    }
    if "decision_clock" in document:
        view["decision_clock"] = document["decision_clock"]
    if "decision_clock_domain" in document:
        view["decision_clock_domain"] = document["decision_clock_domain"]
    quote = causal_quote_context(document)
    if quote is not None:
        view["quote_context"] = quote
    return view


def sample_pairs(documents: list[dict], per_stratum: int = 32, seed: str = "d097-v1"):
    """Hash-reservoir sampling over the complete within-cluster pair universe."""
    if per_stratum < 1:
        raise ValueError("sample size must be positive")
    if len({doc["id"] for doc in documents}) != len(documents):
        raise ValueError("duplicate document IDs")
    groups = defaultdict(list)
    for doc in documents:
        groups[doc["cluster_id"]].append(doc)
    populations = Counter()
    reservoirs = defaultdict(list)
    for cluster_id in sorted(groups):
        members = sorted(groups[cluster_id], key=lambda doc: doc["id"])
        for a, b in itertools.combinations(members, 2):
            stratum = pair_stratum(a, b)
            pair_key = a["id"] + "\0" + b["id"]
            rank = rank_id(seed, pair_key)
            populations[stratum] += 1
            reservoirs[stratum].append((rank, pair_key, a, b))
            # Keep a bounded reservoir while retaining an exact population count.
            if len(reservoirs[stratum]) >= max(2 * per_stratum, 1):
                reservoirs[stratum] = sorted(reservoirs[stratum])[:per_stratum]
    result = []
    for stratum in sorted(reservoirs):
        for rank, pair_key, a, b in sorted(reservoirs[stratum])[:per_stratum]:
            result.append({"audit_id": "q-" + rank[:24], "stratum": stratum,
                           "a": a["id"], "b": b["id"]})
    return result, dict(populations)


def wilson(successes: int, trials: int, z: float = 1.96):
    if not trials:
        return None
    p = successes / trials
    denominator = 1 + z * z / trials
    midpoint = (p + z * z / (2 * trials)) / denominator
    half = z * math.sqrt(p * (1 - p) / trials + z * z / (4 * trials * trials)) / denominator
    return [max(0.0, midpoint - half), min(1.0, midpoint + half)]


def pair_estimate(sample: list[dict], populations: dict, labels: dict):
    """UNCERTAIN/missing are failures for a conservative point estimate.

    Population weights correct for unequal sampling fractions. Per-stratum
    results must also be inspected: a dominant exact stratum can conceal poor
    precision in other merges. No pooled binomial interval is implied.
    """
    counts = defaultdict(Counter)
    for pair in sample:
        label = labels.get(pair["audit_id"], "MISSING")
        if label not in {"SAME", "DIFFERENT", "UNCERTAIN", "MISSING"}:
            raise ValueError("invalid pair label")
        counts[pair["stratum"]][label] += 1
    strata = {}
    weighted = 0.0
    total = sum(populations.values())
    for stratum, population in sorted(populations.items()):
        n = sum(counts[stratum].values())
        k = counts[stratum]["SAME"]
        strata[stratum] = {"population_pairs": population, "sample_pairs": n,
                           "labels": dict(counts[stratum]),
                           "conservative_precision": k / n if n else None,
                           "wilson_95": wilson(k, n)}
        if n:
            weighted += population * k / n
    complete = all(strata[s]["sample_pairs"] for s in populations)
    return {"strata": strata, "population_pairs": total,
            "weighted_conservative_precision": weighted / total if total and complete else None,
            "gate_status": "DESCRIPTIVE_S10_SAMPLE_ONLY"}


def adjudicate(first: dict, second: dict):
    """Agreement only. Disagreements stay unresolved until explicit adjudication."""
    keys = set(first) | set(second)
    agreed = {}
    disagreements = {}
    for key in sorted(keys):
        if key in first and key in second and first[key] == second[key]:
            agreed[key] = first[key]
        else:
            disagreements[key] = {"first": first.get(key), "second": second.get(key)}
    return agreed, disagreements


def fragmentation(story_by_document: dict, cluster_by_document: dict):
    """Compute sample-local fragmentation; never label it population recall."""
    groups = defaultdict(set)
    for document, story in story_by_document.items():
        if story is not None:
            groups[story].add(cluster_by_document[document])
    repeated = {s: c for s, c in groups.items() if len(c) > 1}
    return {"reference_stories_in_audit_scope": len(groups),
            "fragmented_reference_stories": len(repeated),
            "sample_fragmentation_rate": len(repeated) / len(groups) if groups else None,
            "claim_boundary": "audit retrieval/sample scope only; unseen paraphrases are unmeasured"}
