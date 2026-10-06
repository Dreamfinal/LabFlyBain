"""D099 development reference enumeration, independent of cluster assignments.

Content-bearing outputs belong outside Git. No hydration or semantic screening.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from .audit import rank_id, select
from .clustering import _deep_urls, _embedded_target
from .collector import _safe_output_path
from .fold import Fold, iter_envelopes


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True,
                              indent=2) + "\n", encoding="utf-8", newline="\n")


def domain_links(urls, domains):
    return sorted({domain for url in urls for domain in domains
                   if (urlsplit(url).hostname or "").lower() == domain
                   or (urlsplit(url).hostname or "").lower().endswith("." + domain)})


def english(record):
    langs = record.get("langs", ())
    if isinstance(langs, str):
        langs = [langs]
    return isinstance(langs, (list, tuple)) and "en" in [str(x).lower() for x in langs]


def validate_capture_contract(manifest, warmup_seconds=120):
    """Reject a different historical/early-bound interval as D099 evidence."""
    bounds = manifest.get("bounds", {})
    source = manifest.get("source", {})
    if not manifest.get("complete") or manifest.get("stop_reason") != "time_limit":
        raise ValueError("completed fixed-duration capture required")
    if (bounds.get("seconds") != 1200 or bounds.get("reconnect_every") != 86400
            or bounds.get("max_events") != 300000 or bounds.get("max_bytes") != 1000000000
            or warmup_seconds != 120):
        raise ValueError("capture bounds/warmup differ from the D099 declaration")
    if (source.get("endpoint") != "wss://jetstream.us-east.bsky.network/subscribe"
            or source.get("cursor_field") != "cursor"
            or set(source.get("collections", ())) != {"app.bsky.feed.post", "app.bsky.feed.repost"}
            or manifest.get("decision_clock", {}).get("domain") != "received_monotonic_ns"):
        raise ValueError("canonical D099 source/cursor/local-clock contract required")


def enumerate_reference(envelopes, issuer_manifest, start_ns, end_ns, *, context_sink=None):
    """All applied primary operations; English semantic cards are never screened.

    start_ns/end_ns delimit scoring; prior envelopes supply causal context only.
    Revisions that enter the language scope are retained even when their create
    was absent. Their missing prior create is explicitly left-censored.
    """
    issuers = issuer_manifest["issuers"]
    dids = {x["did"] for x in issuers}
    domains = set(issuer_manifest["residual_domains"])
    fold = Fold(clock_domain="received_monotonic_ns")
    active, repost_targets = {}, {}
    counts, issuer_counts, residual_populations = Counter(), Counter(), Counter()
    primary, residual = [], defaultdict(list)
    for envelope in envelopes:
        event = envelope["event"]
        commit = event.get("commit", {})
        if event.get("kind") != "commit":
            continue
        received = envelope["received_monotonic_ns"]
        if received >= end_ns:
            break
        scored = start_ns <= received
        collection, operation = commit.get("collection"), commit.get("operation")
        author = event.get("did")
        is_primary = author in dids
        uri = f"at://{author}/{collection}/{commit.get('rkey')}"
        previous = active.get(uri)
        status = fold.apply(envelope)["status"]
        if scored:
            counts["fold_" + status] += 1
        if status not in {"applied", "tombstone"}:
            continue
        record = commit.get("record") or {}
        if collection == "app.bsky.feed.repost":
            target = record.get("subject", {}) or repost_targets.get(uri, {})
            target_uri, target_cid = target.get("uri", ""), target.get("cid")
            if operation == "delete":
                repost_targets.pop(uri, None)
            else:
                repost_targets[uri] = target
            target_author = target_uri.split("/")[2] if target_uri.startswith("at://") else None
            if scored and (is_primary or target_author in dids):
                counts["related_native_repost_" + str(operation)] += 1
                target_snapshot = active.get(target_uri)
                if target_snapshot and target_snapshot["cid"] == target_cid:
                    counts["related_native_repost_observed_version"] += 1
            continue
        if collection != "app.bsky.feed.post":
            continue
        if scored and is_primary:
            counts["primary_post_" + str(operation)] += 1
            issuer_counts[author] += 1
        if operation == "delete":
            active.pop(uri, None)
            continue
        urls = sorted(_deep_urls(record.get("text", ""))
                      | _deep_urls(record.get("facets", ()))
                      | _deep_urls(record.get("embed", {})))
        target_uri, target_cid = _embedded_target(record.get("embed", {}))
        target_snapshot = active.get(target_uri)
        context = None
        if target_snapshot and target_cid and target_snapshot["cid"] == target_cid:
            context = {k: target_snapshot[k] for k in
                       ("text", "urls", "observed_ns", "cid")}
        target_author = target_uri.split("/")[2] if target_uri and target_uri.startswith("at://") else None
        if scored and (is_primary or target_author in dids) and target_uri:
            counts["related_native_quote"] += 1
            counts["related_native_quote_observed_version" if context else
                   "related_native_quote_context_unavailable"] += 1
        content_digest = digest(record)
        changed = previous is None or previous["content_digest"] != content_digest
        card_id = "c-" + rank_id("d099-card-v1", str(envelope["local_seq"]))[:24]
        card = {"card_id": card_id, "local_seq": envelope["local_seq"],
                "observed_ns": received, "cursor": event.get("cursor"),
                "time_us": event.get("time_us"), "uri": uri,
                "cid": commit.get("cid"), "author": author,
                "operation": operation, "text": record.get("text", ""),
                "urls": urls, "content_digest": content_digest,
                "quote_context": context, "quote_target_uri": target_uri,
                "left_censored_revision": operation == "update" and previous is None}
        active[uri] = card
        if not scored:
            if is_primary and english(record) and changed:
                counts["warmup_primary_context_cards"] += 1
                if context_sink is not None:
                    context_sink.append(card)
            continue
        if is_primary:
            counts["primary_post_content_operation_with_url" if urls else
                   "primary_post_content_operation_no_link"] += 1
            if domain_links(urls, domains):
                counts["primary_post_content_operation_issuer_domain_link"] += 1
            if target_uri:
                counts["primary_native_quote"] += 1
                counts["primary_quote_context_observed" if context else
                       "primary_quote_context_unavailable"] += 1
            if operation == "update" and not changed:
                counts["primary_same_content_update"] += 1
            if card["left_censored_revision"]:
                counts["primary_left_censored_update"] += 1
            if not english(record):
                counts["primary_non_en_or_missing_langs"] += 1
        if not english(record) or not changed:
            continue
        counts["english_distinct_cards"] += 1
        if is_primary:
            primary.append(card)
            counts["primary_review_cards"] += 1
            counts["primary_review_with_url" if urls else "primary_review_no_link"] += 1
            if domain_links(urls, domains):
                counts["primary_review_issuer_domain_link"] += 1
            continue
        linked = domain_links(urls, domains)
        stratum = "third_party_issuer_domain" if linked else "other_english"
        residual_populations[stratum] += 1
        if linked:
            counts["third_party_issuer_domain_cards"] += 1
        rank = rank_id("d099-residual-v1", card_id)
        residual[stratum].append((rank, card_id, card))
        if len(residual[stratum]) >= 24:
            residual[stratum] = sorted(residual[stratum])[:12]
    sampled = {s: [x[2] for x in sorted(residual[s])[:12]] for s in residual_populations}
    volume = {"counts": dict(counts), "primary_operations_by_did": dict(issuer_counts),
              "scored_seconds": (end_ns - start_ns) / 1e9,
              "residual_populations": dict(residual_populations),
              "residual_samples": {s: len(v) for s, v in sampled.items()},
              "residual_inclusion_probabilities": {
                  s: len(sampled[s]) / n for s, n in residual_populations.items()},
              "primary_complete_review_feasible": len(primary) <= 400,
              "count_denominators": {
                  "primary_post_content_operation_*": "all applied primary creates/updates, including non-English and unchanged updates",
                  "primary_review_*": "all distinct declared-English semantic review cards",
                  "primary_post_create/update/delete": "all applied primary post operations including tombstones"},
              "source_completeness": "UNKNOWN", "short_urls": "not resolved"}
    return primary, sampled, volume


def blind_card(card):
    """No DID, cluster ID, membership, merge reason or screen provenance."""
    view = {k: card[k] for k in ("card_id", "text", "urls", "observed_ns",
                                 "time_us", "operation")}
    view["author_alias"] = "a-" + digest(card["author"])[:12]
    if card.get("quote_context"):
        view["quote_context"] = {k: v for k, v in card["quote_context"].items() if k != "cid"}
    return view


def story_metrics(cards, labels, story_by_card, cluster_by_card):
    """Complete primary ROUTE universe; zero denominator is unmeasured.

    story_by_card must come from blind semantic identity adjudication. This
    function never infers truth from predicted clusters or domain links.
    """
    ids = {c["card_id"] for c in cards}
    if set(labels) != ids or set(story_by_card) != ids or set(cluster_by_card) != ids:
        raise ValueError("complete primary card maps required")
    if any(label not in {"ROUTE", "WATCH", "IGNORE", "UNCERTAIN"} for label in labels.values()):
        raise ValueError("invalid reference label")
    positive_stories = {story_by_card[i] for i in ids if labels[i] == "ROUTE"}
    if None in positive_stories:
        raise ValueError("every ROUTE card needs an independent story identity")
    clusters, route_times = defaultdict(set), {}
    by_id = {c["card_id"]: c for c in cards}
    for i in sorted(ids):
        story = story_by_card[i]
        if story not in positive_stories:
            continue
        if cluster_by_card[i] is not None:
            clusters[story].add(cluster_by_card[i])
        if labels[i] == "ROUTE":
            route_times[story] = min(route_times.get(story, by_id[i]["observed_ns"]),
                                     by_id[i]["observed_ns"])
    represented = sum(bool(clusters[s]) for s in positive_stories)
    fragmented = sum(len(clusters[s]) > 1 for s in positive_stories)
    reverse = defaultdict(set)
    for story, values in clusters.items():
        for cluster in values:
            reverse[cluster].add(story)
    mixed_stories = set().union(*(v for v in reverse.values() if len(v) > 1))
    n = len(positive_stories)
    return {"route_story_ids": n, "represented_story_ids": represented,
            "scoped_layer_coverage": represented / n if n else None,
            "fragmented_story_ids": fragmented, "fragmentation_rate": fragmented / n if n else None,
            "primary_known_false_merged_story_ids": len(mixed_stories),
            "clusters_per_story": {s: len(clusters[s]) for s in sorted(positive_stories)},
            "reference_route_times_ns": route_times,
            "full_cluster_purity": "UNKNOWN unless all cluster members adjudicated",
            "claim": "complete captured declared-English issuer-DID primary scope; no radar recall"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--capture", type=Path, required=True)
    p.add_argument("--issuers", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--warmup-seconds", type=int, default=120)
    args = p.parse_args()
    output = _safe_output_path(args.output)
    if output.exists():
        raise ValueError("new external output required")
    manifest = json.loads((args.capture / "manifest.json").read_text(encoding="utf-8"))
    validate_capture_contract(manifest, args.warmup_seconds)
    start = manifest["started_monotonic_ns"] + args.warmup_seconds * 1_000_000_000
    end = manifest["started_monotonic_ns"] + int(manifest["bounds"]["seconds"] * 1e9)
    if end <= start:
        raise ValueError("warmup consumes entire capture")
    issuers = json.loads(args.issuers.read_text(encoding="utf-8"))
    context = []
    primary, residual, volume = enumerate_reference(iter_envelopes(args.capture), issuers, start, end,
                                                   context_sink=context)
    output.mkdir(parents=True)
    write_json(output / "primary-cards.json", primary)
    write_json(output / "residual-cards.json", residual)
    write_json(output / "warmup-context-cards.json", context)
    write_json(output / "volume.json", volume)
    print(json.dumps(volume, sort_keys=True))


if __name__ == "__main__":
    main()
