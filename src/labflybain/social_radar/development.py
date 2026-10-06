"""Aggregate S10 feasibility evidence; never a radar or locked evaluation."""
from __future__ import annotations
from collections import Counter, defaultdict
from urllib.parse import urlsplit
from .audit import rank_id, select, sample_pairs

SEED = "d095-v1"
FINANCIAL_TERMS = frozenset({"earnings", "revenue", "profit", "shares", "stock", "stocks",
    "nasdaq", "nyse", "inflation", "fed", "rates", "tariff", "tariffs", "acquisition",
    "bankruptcy", "ipo", "sec", "bitcoin", "btc", "ethereum", "eth", "oil", "merger",
    "layoffs", "guidance", "economy", "gdp", "bond", "bonds", "yield", "trade"})


def describe(rows: list[dict], documents: list[dict], start_observation_ns: int, end_observation_ns: int):
    """Receive-order assignments plus immutable create-time document snapshots."""
    groups = defaultdict(list)
    activities = defaultdict(list)
    decisions = set()
    eligible = set()
    for doc in documents:
        groups[doc["cluster_id"]].append(doc)
    for row in rows:
        if row["kind"] in {"create", "repost"}:
            activities[row["cluster_id"]].append(row)
            if row["eligible"]:
                eligible.add(row["cluster_id"])
                decisions.add((row["cluster_id"], row["time_us"] // 300_000_000))
    sizes = Counter(len(v) for v in groups.values())
    observed_seconds = (end_observation_ns - start_observation_ns) / 1e9
    followed = []
    for cluster_id, members in groups.items():
        first_doc = min(members, key=lambda d: d["event_index"])
        first = first_doc["observed_ns"]
        if first < start_observation_ns or first + 1_800_000_000_000 > end_observation_ns:
            continue
        window_activity = [r for r in activities[cluster_id]
                           if first <= r["observed_ns"] <= first + 1_800_000_000_000]
        accounts = {r["account"] for r in window_activity}
        followed.append({"cluster_id": cluster_id, "first_time_us": first_doc["time_us"],
                         "first_event_index": first_doc["event_index"],
                         "first_observed_ns": first,
                         "followup_accounts": len(accounts), "documents": members})
    text_clusters = defaultdict(set)
    for doc in documents:
        if doc["text_hash"]:
            text_clusters[doc["text_hash"]].add(doc["cluster_id"])
    domains = {urlsplit(url).hostname for doc in documents for url in doc["urls"]}
    n = len(groups)
    aggregate = {
        "original_posts": len(documents), "clusters": n,
        "original_singleton_clusters": sizes.get(1, 0),
        "original_singleton_fraction": sizes.get(1, 0) / n if n else None,
        "original_cluster_size_distribution": dict(sorted(sizes.items())),
        "max_original_cluster_size": max(sizes, default=0),
        "native_repost_activity": sum(r["kind"] == "repost" for r in rows),
        "ever_two_account_eligible_clusters": len(eligible),
        "eligible_active_5m_units_create_repost_only": len(decisions),
        "unique_external_domains": len(domains - {None}),
        "assignment_reasons": dict(Counter(r["reason"].split(":")[0] for r in rows)),
        "time_regression_assignments": sum(bool(r["time_regression"]) for r in rows),
        "exact_text_hashes_across_multiple_clusters": sum(len(c) > 1 for c in text_clusters.values()),
        "fully_followed_30m_clusters": len(followed),
        "fully_followed_single_account_clusters": sum(r["followup_accounts"] == 1 for r in followed),
        "right_censored_clusters": n - len(followed),
        "observed_capture_seconds": observed_seconds,
        "claim_boundary": "first-observed short development capture; no warmup, no newsroom benchmark"
    }
    factor = 86_400 / observed_seconds if observed_seconds > 0 else 0
    daily_units = len(decisions) * factor
    sizing = {
        "scaling_basis": "observed short-window rates, not a representative daily estimate",
        "scenario_24h_original_posts": len(documents) * factor,
        "scenario_24h_clusters": n * factor,
        "scenario_24h_eligible_clusters": len(eligible) * factor,
        "scenario_24h_eligible_5m_units": daily_units,
        "two_pass_judge_hours_at_30s_each_snapshot": daily_units * 60 / 3600,
        "two_pass_judge_hours_at_60s_each_snapshot": daily_units * 120 / 3600,
        "candidate_split_hours": {"warmup": 6, "development": 24, "locked": 24},
        "expected_ROUTE_story_count": None,
        "minimum_30_ROUTE_story_sufficiency": "NOT_ESTABLISHED",
        "split_frozen": False
    }
    return aggregate, sizing, followed


def prepare_packets(documents: list[dict], followed: list[dict], per_stratum=32, editorial_limit=32):
    """Return blinded packets plus a separate hidden map kept outside Git."""
    lookup = {doc["id"]: doc for doc in documents}
    pairs, populations = sample_pairs(documents, per_stratum, SEED)
    # Cross-cluster retrieval is bounded and diagnostic, not a reference universe.
    index = defaultdict(list)
    cross = {}
    for doc in sorted(documents, key=lambda d: (d["event_index"], d["id"])):
        candidates = Counter()
        retrieval_tokens = sorted(t for t in doc["tokens"] if len(t) >= 4 and t not in {"https", "http", "com"})[:32]
        for token in retrieval_tokens:
            for earlier in index[token][-16:]:
                if earlier["cluster_id"] != doc["cluster_id"]:
                    candidates[earlier["id"]] += 1
        for other, shared in sorted(candidates.items(), key=lambda p: (-p[1], p[0]))[:4]:
            earlier = lookup[other]
            if shared >= 2 and abs(doc["time_us"] - earlier["time_us"]) <= 1_800_000_000:
                key = other + "\0" + doc["id"]
                cross[key] = {"audit_id": "q-" + rank_id(SEED, key)[:24],
                              "stratum": "cross_cluster_retrieval", "a": other, "b": doc["id"]}
        for token in retrieval_tokens:
            index[token].append(doc)
    cross_sample = select(cross.values(), SEED, 64, key=lambda p: p["audit_id"])
    hidden_pairs = pairs + cross_sample
    def view(doc):
        return {"text": doc["text"], "urls": doc["urls"], "time_us": doc["time_us"]}
    pair_packets = [{"audit_id": p["audit_id"], "a": view(lookup[p["a"]]),
                     "b": view(lookup[p["b"]])} for p in hidden_pairs]
    cohorts = {
        "single_account_random": [r for r in followed if r["followup_accounts"] == 1],
        "multi_account_random": [r for r in followed if r["followup_accounts"] >= 2],
        "single_account_financial_enriched": [r for r in followed if r["followup_accounts"] == 1
            and any(FINANCIAL_TERMS & set(d["tokens"]) or any(t.startswith("$") for t in d["tokens"])
                    for d in r["documents"])]
    }
    editorial = []
    hidden_editorial = {}
    for stratum, population in cohorts.items():
        chosen = select(population, SEED + stratum, editorial_limit, key=lambda r: r["cluster_id"])
        for item in chosen:
            audit_id = "e-" + rank_id(SEED, item["cluster_id"])[:24]
            if audit_id in hidden_editorial:
                hidden_editorial[audit_id]["strata"].append(stratum)
                continue
            hidden_editorial[audit_id] = {"cluster_id": item["cluster_id"],
                "followup_accounts": item["followup_accounts"], "strata": [stratum]}
            docs = sorted(item["documents"], key=lambda d: d["event_index"])[:10]
            editorial.append({"audit_id": audit_id, "snapshot_time_us": item["first_time_us"],
                # First-observed causal snapshot only; later content not shown.
                "posts": [view(d) for d in docs if d["event_index"] <= item["first_event_index"]]})
    return {"pair_packets": sorted(pair_packets, key=lambda p: rank_id(SEED, p["audit_id"])),
            "editorial_packets": sorted(editorial, key=lambda p: rank_id(SEED, p["audit_id"]))}, {
            "within_pairs": pairs, "cross_pairs": cross_sample, "pair_populations": populations,
            "editorial": hidden_editorial, "editorial_population_counts": {k: len(v) for k, v in cohorts.items()},
            "cross_retrieval_population_pairs": len(cross)}
