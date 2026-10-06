"""Prepare the pre-output D099 joint development audit; no label input."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from .audit import blind_document_view, rank_id, sample_pairs, select
from .collector import _safe_output_path
from .clustering import normalize_text
from .reference import blind_card, validate_capture_contract, write_json


def prepare_joint(primary, residual, documents, assignments, start_ns, end_ns, *, warmup_context=()):
    """Samples use fixed predeclared seeds. Ground truth never selects clusters."""
    docs = [d for d in documents if start_ns <= d["observed_ns"] < end_ns]
    within, populations = sample_pairs(docs, seed="d099-pairs-v1")
    docs_by_id = {d["id"]: d for d in docs}
    pairs = [{"audit_id": p["audit_id"],
              "left": blind_document_view(docs_by_id[p["a"]]),
              "right": blind_document_view(docs_by_id[p["b"]])} for p in within]
    all_cards = list(primary) + [c for s in sorted(residual) for c in residual[s]]
    if len({c["card_id"] for c in all_cards}) != len(all_cards):
        raise ValueError("card IDs collide")
    keys = {(c["uri"], c["cid"], c["observed_ns"]): c for c in list(warmup_context) + primary}
    primary_clusters = {c["card_id"]: None for c in primary}
    units, cluster_snapshots = {}, defaultdict(dict)
    owned_clusters = set()
    # Ownership is established causally by primary originals, including warmup.
    # Reposts/other activity in those clusters create units but never enlarge the
    # independent issuer-DID card or story denominator.
    for row in assignments:
        if row["observed_ns"] >= end_ns:
            break
        if row.get("kind") == "delete":
            cluster_snapshots[row["cluster_id"]].pop(row["uri"], None)
            continue
        if row.get("kind") not in {"create", "update", "repost"}:
            continue
        key = (row["uri"], row["cid"], row["observed_ns"])
        cluster = row["cluster_id"]
        if key in keys:
            card = keys[key]
            owned_clusters.add(cluster)
            cluster_snapshots[cluster][card["uri"]] = card
            if card["card_id"] in primary_clusters:
                primary_clusters[card["card_id"]] = cluster
        if cluster not in owned_clusters or row["observed_ns"] < start_ns:
            continue
        bucket = (row["observed_ns"] - start_ns) // (300 * 1_000_000_000)
        unit_key = f"{cluster}\0{bucket}"
        if unit_key not in units:
            units[unit_key] = {"unit_key": unit_key, "cards": [], "observed_ns": row["observed_ns"]}
        unit = units[unit_key]
        snapshot = sorted(cluster_snapshots[cluster].values(),
                          key=lambda c: (c["observed_ns"], c["card_id"]))
        unit["cards"] = snapshot[-10:]
        unit["omitted_primary_members"] = max(0, len(snapshot) - 10)
        unit["observed_ns"] = row["observed_ns"]
    selected_units = select(list(units.values()), "d099-waste-v1", 12, key=lambda u: u["unit_key"])
    waste = [{"audit_id": "w-" + rank_id("d099-waste-v1", u["unit_key"])[:24],
              "observed_ns": u["observed_ns"],
              "cards": [blind_card(c) for c in u["cards"][-10:]]} for u in selected_units]
    # Precision inside the complete primary frame is separately reported. Do
    # not claim all-stream precision applies to issuer stories automatically.
    primary_docs = [{**c, "id": c["card_id"], "cluster_id": primary_clusters[c["card_id"]],
                     "text_hash": hashlib.sha256(normalize_text(c["text"]).encode()).hexdigest()
                     if normalize_text(c["text"]) else None}
                    for c in primary if c["operation"] == "create"
                    and primary_clusters[c["card_id"]] is not None]
    primary_pairs, primary_populations = sample_pairs(primary_docs, seed="d099-primary-pairs-v1")
    by_primary = {d["id"]: d for d in primary_docs}
    scoped_pairs = [{"audit_id": p["audit_id"],
                     "left": blind_document_view(by_primary[p["a"]]),
                     "right": blind_document_view(by_primary[p["b"]])} for p in primary_pairs]
    packet = {"pairs": sorted(pairs + scoped_pairs, key=lambda p: p["audit_id"]),
              "cards": [blind_card(c) for c in sorted(all_cards, key=lambda c: (c["observed_ns"], c["card_id"]))],
              "warmup_context": [blind_card(c) for c in warmup_context],
              "waste": waste}
    hidden = {"within_pairs": within, "pair_populations": populations,
              "primary_pairs": primary_pairs, "primary_pair_populations": primary_populations,
              "primary_clusters_by_card": primary_clusters,
              "primary_card_ids": [c["card_id"] for c in primary],
              "residual_card_ids_by_stratum": {s: [c["card_id"] for c in residual[s]] for s in residual},
              "waste_population": len(units), "waste_sample": len(waste),
              "waste_snapshot_card_cap": 10,
              "waste_selected_omitted_primary_members": [u["omitted_primary_members"] for u in selected_units],
              "waste_inclusion_probability": len(waste) / len(units) if units else None,
              "waste_frame": "all scored create/update/repost activity in causally primary-owned cluster-buckets; primary text snapshot; no all-stream or contestant waste claim"}
    return packet, hidden


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--replay", type=Path, required=True)
    p.add_argument("--capture", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))
    output = _safe_output_path(args.output)
    if output.exists():
        raise ValueError("new external output required")
    capture = read(args.capture / "manifest.json")
    validate_capture_contract(capture)
    start = capture["started_monotonic_ns"] + 120 * 1_000_000_000
    end = capture["started_monotonic_ns"] + int(capture["bounds"]["seconds"] * 1e9)
    assignments = [json.loads(line) for line in (args.replay / "assignments.ndjson").read_text(encoding="utf-8").splitlines()]
    packet, hidden = prepare_joint(read(args.reference / "primary-cards.json"),
                                   read(args.reference / "residual-cards.json"),
                                   read(args.replay / "documents.json"), assignments, start, end,
                                   warmup_context=read(args.reference / "warmup-context-cards.json"))
    output.mkdir(parents=True)
    write_json(output / "blind-packet.json", packet)
    write_json(output / "hidden-map.json", hidden)
    print(json.dumps({"pairs": len(packet["pairs"]), "cards": len(packet["cards"]),
                      "waste": len(packet["waste"]), "pair_populations": hidden["pair_populations"],
                      "primary_pair_populations": hidden["primary_pair_populations"],
                      "waste_population": hidden["waste_population"]}, sort_keys=True))


if __name__ == "__main__":
    main()
