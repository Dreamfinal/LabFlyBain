"""Aggregate S10 feasibility evidence; never a radar or locked evaluation."""
from __future__ import annotations
from collections import Counter, defaultdict
from urllib.parse import urlsplit
from .audit import blind_document_view, rank_id, select, sample_pairs

SEED = "d097-v1"
FOLLOWUP_WINDOW_SECONDS = 1_800
BUCKET_SECONDS = 300
LOCAL_CLOCK_DOMAIN = "received_monotonic_ns"
FINANCIAL_TERMS = frozenset({"earnings", "revenue", "profit", "shares", "stock", "stocks",
    "nasdaq", "nyse", "inflation", "fed", "rates", "tariff", "tariffs", "acquisition",
    "bankruptcy", "ipo", "sec", "bitcoin", "btc", "ethereum", "eth", "oil", "merger",
    "layoffs", "guidance", "economy", "gdp", "bond", "bonds", "yield", "trade"})


def _clock_value(item: dict) -> tuple[int, str]:
    """Return the causal clock and explicit unit domain for a row/document."""

    value = item.get("decision_clock")
    domain = item.get("decision_clock_domain")
    if isinstance(value, int) and not isinstance(value, bool):
        if domain is None:
            raise ValueError("decision_clock requires explicit decision_clock_domain")
        return value, str(domain)
    value = item.get("observed_ns", item.get("received_monotonic_ns"))
    if isinstance(value, int) and not isinstance(value, bool):
        return value, LOCAL_CLOCK_DOMAIN
    value = item.get("time_us")
    if isinstance(value, int) and not isinstance(value, bool):
        return value, "legacy_provider_time_us"
    raise ValueError("document/row requires integer decision_clock, observed_ns, or time_us")


def _observation_ns(item: dict) -> int | None:
    value = item.get("observed_ns", item.get("received_monotonic_ns"))
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return None


def _clock_scale(domain: str) -> int:
    return 1_000_000_000 if domain == LOCAL_CLOCK_DOMAIN else 1_000_000


def _bucket_key(item: dict) -> tuple[str, int]:
    value, domain = _clock_value(item)
    return domain, value // (BUCKET_SECONDS * _clock_scale(domain))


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
                decisions.add((row["cluster_id"], _bucket_key(row)))
    sizes = Counter(len(v) for v in groups.values())
    observed_seconds = (end_observation_ns - start_observation_ns) / 1e9
    followed = []
    for cluster_id, members in groups.items():
        first_doc = min(members, key=lambda d: d["event_index"])
        first_observed_ns = _observation_ns(first_doc)
        if first_observed_ns is not None:
            first, first_domain = first_observed_ns, LOCAL_CLOCK_DOMAIN
        else:
            first, first_domain = _clock_value(first_doc)
        # Development replay uses local receive nanoseconds.  The legacy
        # provider-time fallback is retained for old synthetic fixtures only.
        if first_domain == LOCAL_CLOCK_DOMAIN:
            followup_ticks = FOLLOWUP_WINDOW_SECONDS * _clock_scale(first_domain)
            capture_start, capture_end = start_observation_ns, end_observation_ns
        else:
            # A provider-time clock cannot be compared with monotonic capture
            # bounds.  Without an observed local clock this cluster is
            # right-censored rather than being assigned fabricated bounds.
            continue
        if first < capture_start or first + followup_ticks > capture_end:
            continue
        window_activity = [
            r
            for r in activities[cluster_id]
            if (
                (_observation_ns(r) is not None and first <= _observation_ns(r) <= first + followup_ticks)
                or (
                    _observation_ns(r) is None
                    and _clock_value(r)[1] == first_domain
                    and first <= _clock_value(r)[0] <= first + followup_ticks
                )
            )
        ]
        accounts = {r["account"] for r in window_activity}
        followed.append({"cluster_id": cluster_id, "first_time_us": first_doc.get("time_us"),
                         "first_event_index": first_doc["event_index"],
                         "first_observed_ns": first,
                         "first_decision_clock": first,
                         "decision_clock_domain": first_domain,
                         "followup_accounts": len(accounts), "documents": members})
    text_clusters = defaultdict(set)
    for doc in documents:
        text_hash = doc.get("text_hash", doc.get("normalized_text_hash"))
        if text_hash:
            text_clusters[text_hash].add(doc["cluster_id"])
    domains = {urlsplit(url).hostname for doc in documents for url in doc.get("urls", ())}
    clock_domains = sorted({_clock_value(item)[1] for item in [*rows, *documents]}) if rows or documents else []
    guard_counts = Counter(
        guard
        for row in rows
        for guard in row.get("anchor_guards", ())
    )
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
        "anchor_guard_counts": dict(sorted(guard_counts.items())),
        "decision_clock_domains": clock_domains,
        "single_source_reference_material_preserved": True,
        "account_count_role": "numeric_attention_signal_only; no hidden-universe exclusion",
        "time_regression_assignments": sum(bool(r.get("time_regression")) for r in rows),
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
    groups = defaultdict(list)
    for doc in documents:
        groups[doc["cluster_id"]].append(doc)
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
            doc_clock, doc_domain = _clock_value(doc)
            earlier_clock, earlier_domain = _clock_value(earlier)
            same_domain = doc_domain == earlier_domain
            window = FOLLOWUP_WINDOW_SECONDS * _clock_scale(doc_domain)
            if shared >= 2 and same_domain and abs(doc_clock - earlier_clock) <= window:
                key = other + "\0" + doc["id"]
                cross[key] = {"audit_id": "q-" + rank_id(SEED, key)[:24],
                              "stratum": "cross_cluster_retrieval", "a": other, "b": doc["id"]}
        for token in retrieval_tokens:
            index[token].append(doc)
    cross_sample = select(cross.values(), SEED, 64, key=lambda p: p["audit_id"])
    hidden_pairs = pairs + cross_sample
    pair_packets = [{"audit_id": p["audit_id"], "a": blind_document_view(lookup[p["a"]]),
                     "b": blind_document_view(lookup[p["b"]])} for p in hidden_pairs]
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
                "posts": [blind_document_view(d) for d in docs if d["event_index"] <= item["first_event_index"]]})
    followed_by_cluster = {item["cluster_id"]: item for item in followed}
    reference_clusters = []
    for cluster_id in sorted(groups):
        members = sorted(groups[cluster_id], key=lambda d: (d["event_index"], d["id"]))
        first = members[0]
        followed_item = followed_by_cluster.get(cluster_id)
        first_clock, first_domain = _clock_value(first)
        reference_clusters.append(
            {
                "cluster_id": cluster_id,
                "document_ids": [doc["id"] for doc in members],
                "first_event_index": first["event_index"],
                "first_time_us": first.get("time_us"),
                "first_decision_clock": first_clock,
                "decision_clock_domain": first_domain,
                "fully_followed": followed_item is not None,
                "followup_accounts": (
                    followed_item["followup_accounts"] if followed_item is not None else None
                ),
                "account_count_role": "numeric_attention_signal_only",
            }
        )
    return {"pair_packets": sorted(pair_packets, key=lambda p: rank_id(SEED, p["audit_id"])),
            "editorial_packets": sorted(editorial, key=lambda p: rank_id(SEED, p["audit_id"]))}, {
            "within_pairs": pairs, "cross_pairs": cross_sample, "pair_populations": populations,
            "editorial": hidden_editorial, "editorial_population_counts": {k: len(v) for k, v in cohorts.items()},
            "cross_retrieval_population_pairs": len(cross),
            "reference_universe": {
                "clusters": reference_clusters,
                "cluster_count": len(reference_clusters),
                "single_source_clusters_preserved": sum(
                    item.get("followup_accounts") == 1 for item in reference_clusters
                ),
                "right_censored_clusters": sum(
                    not item["fully_followed"] for item in reference_clusters
                ),
                "excluded_by_account_count": 0,
                "account_count_role": "numeric_attention_signal_only; no hidden-universe exclusion",
            }}
