"""Join bounded blind audit labels to a hidden development map after judging."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from .audit import adjudicate, pair_estimate
from .collector import _safe_output_path
from .replay import write_json, pin


PAIR_LABELS = {"SAME", "DIFFERENT", "UNCERTAIN"}
EDITORIAL_LABELS = {"ROUTE", "WATCH", "IGNORE", "UNCERTAIN"}


def validate_hidden_map(hidden: dict, packet: dict):
    packet_pairs = [p["audit_id"] for p in packet["pair_packets"]]
    packet_editorial = [p["audit_id"] for p in packet["editorial_packets"]]
    within = hidden["within_pairs"]
    cross = hidden["cross_pairs"]
    within_ids = [p["audit_id"] for p in within]
    cross_ids = [p["audit_id"] for p in cross]
    if (len(set(packet_pairs)) != len(packet_pairs)
            or len(set(packet_editorial)) != len(packet_editorial)
            or len(set(within_ids)) != len(within_ids)
            or len(set(cross_ids)) != len(cross_ids)
            or set(within_ids) & set(cross_ids)
            or set(within_ids) | set(cross_ids) != set(packet_pairs)
            or set(hidden["editorial"]) != set(packet_editorial)):
        raise ValueError("hidden map and blinded packet IDs are inconsistent")
    populations = hidden["pair_populations"]
    samples = Counter(p["stratum"] for p in within)
    if set(samples) - set(populations):
        raise ValueError("hidden pair stratum is absent from population counts")
    for stratum, population in populations.items():
        if type(population) is not int or population < samples[stratum] or population < 0:
            raise ValueError("invalid pair population/sample metadata")
        if population > 0 and samples[stratum] == 0:
            raise ValueError("positive pair population has no sampled pairs")
    if any(p["stratum"] != "cross_cluster_retrieval" for p in cross):
        raise ValueError("invalid cross-cluster stratum")
    if hidden["cross_retrieval_population_pairs"] < len(cross):
        raise ValueError("cross-cluster sample exceeds retrieval population")
    editorial_samples = Counter()
    for mapping in hidden["editorial"].values():
        strata = mapping["strata"]
        if not strata or len(set(strata)) != len(strata):
            raise ValueError("invalid editorial sample strata")
        editorial_samples.update(strata)
    for stratum, n in editorial_samples.items():
        population = hidden["editorial_population_counts"].get(stratum)
        if type(population) is not int or population < n:
            raise ValueError("editorial sample exceeds population")


def validate_pass(value: dict, packet: dict):
    expected_pairs = {p["audit_id"] for p in packet["pair_packets"]}
    expected_editorial = {p["audit_id"] for p in packet["editorial_packets"]}
    pair_rows = value.get("pairs", [])
    editorial_rows = value.get("editorial", [])
    if len({r["audit_id"] for r in pair_rows}) != len(pair_rows):
        raise ValueError("duplicate pair label IDs")
    if len({r["audit_id"] for r in editorial_rows}) != len(editorial_rows):
        raise ValueError("duplicate editorial label IDs")
    if {r["audit_id"] for r in pair_rows} != expected_pairs:
        raise ValueError("pair labels do not exactly match blinded packet IDs")
    if {r["audit_id"] for r in editorial_rows} != expected_editorial:
        raise ValueError("editorial labels do not exactly match blinded packet IDs")
    if any(r["label"] not in PAIR_LABELS for r in pair_rows):
        raise ValueError("invalid pair label")
    if any(r["label"] not in EDITORIAL_LABELS for r in editorial_rows):
        raise ValueError("invalid editorial label")
    return {r["audit_id"]: r["label"] for r in pair_rows}, {
        r["audit_id"]: r["label"] for r in editorial_rows}


def finalize(evidence: Path, first_path: Path, second_path: Path, adjudication_path: Path | None = None):
    evidence = _safe_output_path(evidence)
    packet = json.loads((evidence / "blind-packets.json").read_text(encoding="utf-8"))
    hidden = json.loads((evidence / "hidden-audit-map.json").read_text(encoding="utf-8"))
    validate_hidden_map(hidden, packet)
    first = json.loads(first_path.read_text(encoding="utf-8"))
    second = json.loads(second_path.read_text(encoding="utf-8"))
    pa, ea = validate_pass(first, packet)
    pb, eb = validate_pass(second, packet)
    agreed_pairs, pair_disagreements = adjudicate(pa, pb)
    agreed_editorial, editorial_disagreements = adjudicate(ea, eb)
    adjudicated = {"pairs": {}, "editorial": {}}
    if adjudication_path is not None:
        value = json.loads(adjudication_path.read_text(encoding="utf-8"))
        for category, disagreements, allowed in [
                ("pairs", pair_disagreements, PAIR_LABELS),
                ("editorial", editorial_disagreements, EDITORIAL_LABELS)]:
            rows = value.get(category, [])
            if len({r["audit_id"] for r in rows}) != len(rows):
                raise ValueError("duplicate adjudication IDs")
            for row in rows:
                if row["audit_id"] not in disagreements or row["label"] not in allowed or not row.get("reason"):
                    raise ValueError("adjudication must resolve a disagreement with a recorded reason")
                adjudicated[category][row["audit_id"]] = row["label"]
    pair_labels = dict(agreed_pairs, **adjudicated["pairs"])
    editorial_labels = dict(agreed_editorial, **adjudicated["editorial"])
    estimate = pair_estimate(hidden["within_pairs"], hidden["pair_populations"], pair_labels)
    cross_counts = Counter(pair_labels.get(p["audit_id"], "UNRESOLVED") for p in hidden["cross_pairs"])
    within_disagreements = sum(p["audit_id"] in pair_disagreements for p in hidden["within_pairs"])
    editorial_strata = defaultdict(Counter)
    singleton_routes = []
    for audit_id, mapping in hidden["editorial"].items():
        label = editorial_labels.get(audit_id, "UNRESOLVED")
        for stratum in mapping["strata"]:
            editorial_strata[stratum][label] += 1
        if label == "ROUTE" and mapping["followup_accounts"] == 1:
            singleton_routes.append(audit_id)
    report = json.loads((evidence / "aggregate.json").read_text(encoding="utf-8"))
    report["audit"].update({
        "judgments": "TWO_BLIND_PASSES_WITH_EXPLICIT_ADJUDICATION_OR_UNRESOLVED",
        "pair_precision": estimate,
        "within_pair_initial_disagreements": within_disagreements,
        "all_pair_initial_disagreements": len(pair_disagreements),
        "all_pair_unresolved": len(pair_disagreements) - len(adjudicated["pairs"]),
        "cross_cluster_retrieval_labels": dict(cross_counts),
        "cross_cluster_fragmentation_evidence": cross_counts.get("SAME", 0),
        "reference_story_fragmentation_global": None,
        "fragmentation_claim_boundary": "pair retrieval detects fragmentation but is not an independently enumerated story universe",
        "editorial_initial_disagreements": len(editorial_disagreements),
        "editorial_unresolved": len(editorial_disagreements) - len(adjudicated["editorial"]),
        "editorial_sample_labels_by_stratum": {k: dict(v) for k, v in sorted(editorial_strata.items())},
        "sampled_fully_followed_single_account_ROUTE_clusters": len(singleton_routes),
        "verified_single_source_scoops": None,
        "eligibility_claim_boundary": "bounded causal first-snapshot audit; enriched sample is not a prevalence estimate",
        "judge_call_boundary": "bounded offline audit only, no judge output fed to normalization/clustering/radar"
    })
    # Individual judgments and disagreement IDs are external evidence only.
    write_json(evidence / "disagreements.json", {"pairs": pair_disagreements,
                                               "editorial": editorial_disagreements})
    write_json(evidence / "final-aggregate.json", report)
    label_paths = [first_path, second_path] + ([adjudication_path] if adjudication_path else [])
    write_json(evidence / "judgment-pins.json", [pin(p) for p in label_paths])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--first", type=Path, required=True)
    parser.add_argument("--second", type=Path, required=True)
    parser.add_argument("--adjudication", type=Path)
    args = parser.parse_args()
    result = finalize(args.evidence, args.first, args.second, args.adjudication)
    print(json.dumps(result["audit"], sort_keys=True))


if __name__ == "__main__":
    main()
