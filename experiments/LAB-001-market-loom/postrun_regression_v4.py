"""Post-replay headline-anchor regression. Never imported by athletes.

Anchor recovery is structural evidence, not an editorial PASS. Categories
describe the first missing stage; near-copy rejection is not presumed wrong.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("regression_arena", BASE / "angle_arena_v2.py")
arena = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(arena)

def normal(title: str) -> str:
    return " ".join(title.casefold().split())

def analyze(cards: list[dict], events: list[dict], candidates: list[dict], references: list[dict], rounds: list[dict]) -> dict:
    raw_by_title = {}
    for commit in rounds:
        for raw in commit["input"]["records"]:
            raw_by_title.setdefault(normal(raw["title"]), set()).add(raw["record_id"])
    event_ids = {row["record_id"] for row in events}
    emitted_sets = [{normal(g["summary"]) for g in card["evidence_groups"]} for card in cards]
    cited_titles = set().union(*emitted_sets) if emitted_sets else set()
    rows = []
    for reference in references:
        anchors = {normal(g["summary"]) for g in reference["evidence_groups"]}
        ids_by_anchor = [raw_by_title.get(title, set()) for title in sorted(anchors)]
        candidate_matches = [c for c in candidates if all(set(c["event_record_ids"]) & ids for ids in ids_by_anchor)]
        emitted_matches = [card["discovery_id"] for card, titles in zip(cards, emitted_sets) if anchors <= titles]
        if emitted_matches:
            category = "emitted_anchor_set"
        elif any(not (ids & event_ids) for ids in ids_by_anchor):
            category = "event_absent_or_deduplicated"
        elif not candidate_matches:
            category = "relation_candidate_absent"
        elif any(c["pending_at_end"] for c in candidate_matches):
            category = "ranking_threshold_or_delivery_pending"
        else:
            category = "resolved_by_diversity_or_candidate_update"
        rows.append({"reference_id": reference["discovery_id"], "anchors": sorted(anchors),
                     "category": category, "candidate_ids": [c["discovery_id"] for c in candidate_matches],
                     "emitted_ids": emitted_matches, "all_anchors_cited_anywhere": anchors <= cited_titles,
                     "at_least_one_anchor_cited": bool(anchors & cited_titles)})
    return {"references": len(rows), "same_card_anchor_sets_recovered": sum(bool(r["emitted_ids"]) for r in rows),
            "all_anchors_cited_anywhere": sum(r["all_anchors_cited_anywhere"] for r in rows),
            "at_least_one_anchor_cited": sum(r["at_least_one_anchor_cited"] for r in rows),
            "failure_categories": {cat:sum(r["category"] == cat for r in rows) for cat in sorted({r["category"] for r in rows})},
            "rows": rows}

def replay(code_trial: str, fly_trial: str, name: str) -> dict:
    if not name or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in name):
        raise ValueError("invalid_name")
    dest = arena.WORKSPACE / "artifacts/code-fly-expansion-v4" / name
    dest.mkdir(exist_ok=False)
    hashes = {}
    def load(path):
        raw = path.read_bytes()
        hashes[str(path.relative_to(arena.WORKSPACE))] = hashlib.sha256(raw).hexdigest()
        return json.loads(raw)
    # Only run after both complete trials exist. Matrix reads occur below.
    trials = {}
    for player, trial in [("code",code_trial),("fly",fly_trial)]:
        root = dest.parent / trial
        summary = load(root / "summary.json")
        if (summary["player"] != player or not summary["full_feed_completed"]
                or summary["matrix_runtime_input"] is not False or summary["raw_records"] != 686):
            raise ValueError("full_raw_trial_required")
        trials[player] = (root, summary)
    application = load(arena.WORKSPACE / "artifacts/news-matrix-v11/review/review-application-v1.json")
    result = {"method":"postrun_v11_headline_anchor_regression_v2", "source_hashes": hashes,
              "scope":"Development-only structural anchor regression; no claim of recovered question, PASS, unseen recall, or independent discovery. Matrix is read only in this separate post-run process.", "players":{}}
    for player, (root, summary) in trials.items():
        reference_path = arena.WORKSPACE / f"artifacts/code-fly-expansion-v3/{player}-matrix-v11-r1/discovery-index.json"
        refs = load(reference_path)
        expected = application["equivalence_coverage"][player]
        if len(refs) != 40 or expected["applied_v8_verdict_counts"] != {"PASS":40,"DUPLICATE":0,"REJECT":0}:
            raise ValueError("reviewed_40_pass_scope_invalid")
        if hashlib.sha256(reference_path.read_bytes()).hexdigest() != expected["actual_v11_index_sha256"]:
            raise ValueError("reviewed_reference_changed")
        result["players"][player] = analyze(load(root/"discovery-index.json"), load(root/"event-index.json"),
             load(root/"candidate-index.json"), refs, [load(p) for p in sorted((root/"rounds").glob("*/commit.json"))])
    arena.save(dest/"regression.json",result)
    return {player:{k:v for k,v in row.items() if k!="rows"} for player,row in result["players"].items()}

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--code-trial",required=True)
    p.add_argument("--fly-trial",required=True)
    p.add_argument("--name",required=True)
    a=p.parse_args()
    print(json.dumps(replay(a.code_trial,a.fly_trial,a.name),ensure_ascii=False))
