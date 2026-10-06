"""Strict D099 blind label validation and aggregate-only joint reporting."""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from .audit import adjudicate, pair_estimate
from .reference import digest, story_metrics


PAIR_LABELS = {"SAME", "DIFFERENT", "UNCERTAIN"}
CARD_LABELS = {"ROUTE", "WATCH", "IGNORE", "UNCERTAIN"}


def validate_rows(rows, expected, key, permitted):
    mapping = {}
    for row in rows:
        identifier = row.get(key)
        if identifier not in expected or identifier in mapping:
            raise ValueError("unexpected or duplicate judgment ID")
        if row.get("label") not in permitted or not isinstance(row.get("reason"), str):
            raise ValueError("invalid judgment label/reason")
        mapping[identifier] = row
    if set(mapping) != set(expected):
        raise ValueError("incomplete judgment IDs")
    return mapping


def validate_pass(packet, judgment):
    return {
        "pairs": validate_rows(judgment["pairs"], {p["audit_id"] for p in packet["pairs"]}, "audit_id", PAIR_LABELS),
        "cards": validate_rows(judgment["cards"], {p["card_id"] for p in packet["cards"]}, "card_id", CARD_LABELS),
        "waste": validate_rows(judgment["waste"], {p["audit_id"] for p in packet["waste"]}, "audit_id", CARD_LABELS),
    }


def disagreement_packet(packet, first, second):
    a, b = validate_pass(packet, first), validate_pass(packet, second)
    def different(section, key):
        return [{**p, "pass_a": a[section][p[key]], "pass_b": b[section][p[key]]}
                for p in packet[section] if a[section][p[key]]["label"] != b[section][p[key]]["label"]]
    return {"pairs": different("pairs", "audit_id"),
            # Always perform a separate blind semantic identity adjudication.
            "cards": [{**p, "pass_a": a["cards"][p["card_id"]],
                       "pass_b": b["cards"][p["card_id"]]} for p in packet["cards"]],
            "waste": different("waste", "audit_id"),
            "warmup_context": packet.get("warmup_context", [])}


def finalize_joint(packet, hidden, primary, first, second, resolution):
    a, b = validate_pass(packet, first), validate_pass(packet, second)
    wanted = disagreement_packet(packet, first, second)
    resolved = validate_pass(wanted, resolution)
    final = {}
    disagreements = {}
    for section in ("pairs", "cards", "waste"):
        labels_a = {i: r["label"] for i, r in a[section].items()}
        labels_b = {i: r["label"] for i, r in b[section].items()}
        agreed, differences = adjudicate(labels_a, labels_b)
        disagreements[section] = len(differences)
        if section == "cards":
            for i, row in resolved[section].items():
                if i in agreed and row["label"] != agreed[i]:
                    raise ValueError("adjudication cannot rewrite agreed labels")
        final[section] = {**agreed, **{i: resolved[section][i]["label"] for i in differences}}
    primary_ids = set(hidden["primary_card_ids"])
    if primary_ids != {c["card_id"] for c in primary}:
        raise ValueError("primary enumeration does not match hidden map")
    story_by_card = {}
    descriptor_by_key = {}
    for i, row in resolved["cards"].items():
        key, descriptor = row.get("event_key"), row.get("event_descriptor")
        if row["label"] == "ROUTE" and (not isinstance(key, str) or not key or
                                            not isinstance(descriptor, str) or not descriptor):
            raise ValueError("ROUTE needs independently adjudicated semantic identity")
        if key is not None:
            if not isinstance(key, str) or not isinstance(descriptor, str) or not descriptor:
                raise ValueError("event keys require nonempty semantic descriptors")
            if key in descriptor_by_key and descriptor_by_key[key] != descriptor:
                raise ValueError("one event_key must have one canonical descriptor")
            descriptor_by_key[key] = descriptor
        if i in primary_ids:
            story_by_card[i] = "s-" + digest({"namespace": "d099-semantic-event-v1", "descriptor": descriptor}) if key else None
    primary_labels = {i: final["cards"][i] for i in primary_ids}
    if len(set(descriptor_by_key.values())) != len(descriptor_by_key):
        raise ValueError("different event keys need distinct canonical event descriptors")
    stories = story_metrics(primary, primary_labels, story_by_card, hidden["primary_clusters_by_card"])
    all_pairs = pair_estimate(hidden["within_pairs"], hidden["pair_populations"], final["pairs"])
    scoped_pairs = pair_estimate(hidden["primary_pairs"], hidden["primary_pair_populations"], final["pairs"])
    for estimate in (all_pairs, scoped_pairs):
        precision = estimate["weighted_conservative_precision"]
        estimate["unchanged_proposal"] = 0.90
        estimate["proposal_result"] = "NOT_ESTABLISHED" if precision is None else "PASS_POINT_ESTIMATE_ONLY" if precision >= 0.90 else "FAIL"
    n = sum(len(packet[s]) for s in ("pairs", "cards", "waste"))
    card_ids = sorted(a["cards"])
    descriptor_differences = sum(a["cards"][i].get("event_descriptor") !=
                                 b["cards"][i].get("event_descriptor") for i in card_ids)
    presence_differences = sum(bool(a["cards"][i].get("event_key")) !=
                               bool(b["cards"][i].get("event_key")) for i in card_ids)
    compared_pairs, grouping_differences = 0, 0
    for left, right in combinations(card_ids, 2):
        ka1, ka2 = a["cards"][left].get("event_key"), a["cards"][right].get("event_key")
        kb1, kb2 = b["cards"][left].get("event_key"), b["cards"][right].get("event_key")
        if all(isinstance(k, str) and k for k in (ka1, ka2, kb1, kb2)):
            compared_pairs += 1
            grouping_differences += (ka1 == ka2) != (kb1 == kb2)
    times = [x.get("timing", {}).get("elapsed_wall_seconds") for x in (first, second, resolution)]
    return {
        "development_only": True, "state_id": "S10", "protocol_frozen": False,
        "global_create_pair_audit": all_pairs, "primary_create_pair_audit": scoped_pairs,
        "primary_reference": {"cards": len(primary), "labels": dict(Counter(primary_labels.values())), **stories},
        "residual_labels": {s: dict(Counter(final["cards"][i] for i in ids))
                            for s, ids in hidden["residual_card_ids_by_stratum"].items()},
        "waste_reference": {"population": hidden["waste_population"], "sample": len(packet["waste"]),
                            "labels": dict(Counter(final["waste"].values())),
                            "snapshot_card_cap": hidden.get("waste_snapshot_card_cap", 10),
                            "selected_omitted_primary_members": hidden.get("waste_selected_omitted_primary_members", []),
                            "frame": hidden["waste_frame"]},
        "judging": {"two_pass_units_each": n, "label_disagreements": disagreements,
                    "label_disagreement_rate": sum(disagreements.values()) / n if n else None,
                    "identity_descriptor_text_disagreements": descriptor_differences,
                    "identity_descriptor_text_disagreement_rate": descriptor_differences / len(card_ids) if card_ids else None,
                    "identity_presence_disagreements": presence_differences,
                    "semantic_grouping_comparable_card_pairs": compared_pairs,
                    "semantic_grouping_disagreements": grouping_differences,
                    "semantic_grouping_disagreement_rate": grouping_differences / compared_pairs if compared_pairs else None,
                    "identity_disagreement_boundary": "descriptor text differences are syntactic; grouping differences compare independent event-key equivalence relations",
                    "semantic_identity_adjudication_cards": len(wanted["cards"]),
                    "adjudication_units": sum(len(wanted[s]) for s in ("pairs", "cards", "waste")),
                    "measured_wall_seconds_by_pass": times,
                    "total_measured_judging_wall_seconds": sum(times) if all(isinstance(t, (int, float)) and not isinstance(t, bool) and t >= 0 for t in times) else None,
                    "timing_boundary": "actual automated pass wall time including file/tool overhead; not human judge-hours",
                    "independence": "fresh internal same-model contexts; not Rex/GPT or inter-model freeze review"},
        "at_least_30_route_story_plausibility": "NOT_ESTABLISHED_FROM_SHORT_FIXED_WINDOW",
        "all_stream_story_recall": None,
    }, {"labels": final, "primary_story_by_card": story_by_card,
        "adjudicated_descriptor_by_key": descriptor_by_key}
