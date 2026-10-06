"""Deterministic S10 audit sampling and estimators; labels never enter clustering.

No source content belongs in a committed report. Packets/maps live externally.
Sampling covers original-original pairs, not inflated copies of native reposts.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import itertools
import math


def rank_id(seed: str, value: str) -> str:
    return hashlib.sha256((seed + "\0" + value).encode("utf-8")).hexdigest()


def select(items, seed: str, limit: int, key):
    if limit < 0:
        raise ValueError("negative sample limit")
    return sorted(items, key=lambda item: (rank_id(seed, key(item)), key(item)))[:limit]


def pair_stratum(a: dict, b: dict) -> str:
    if a["text_hash"] and a["text_hash"] == b["text_hash"]:
        return "exact"
    if set(a["urls"]) & set(b["urls"]):
        return "url"
    return "other"


def sample_pairs(documents: list[dict], per_stratum: int = 32, seed: str = "d095-v1"):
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
