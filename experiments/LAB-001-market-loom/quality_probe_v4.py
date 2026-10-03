"""Deterministic quality sampling for raw EventGraph V4 development trials.

No LLM, matrix, gold, or holdout input is used.  This probe groups emitted
cards by an editorial signature, chooses one representative per signature,
and creates a deterministic family-stratified sample for semantic review.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("preserved_angle_arena_v2", BASE / "angle_arena_v2.py")
arena = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(arena)

_GENERIC_ENTITIES = frozenset({
    "customers", "buyers", "users", "investors", "developers", "operators",
    "sellers", "workers", "partners", "suppliers", "households", "producers",
    "counterparties", "regulated firms", "shareholders", "employees",
    "passengers", "airlines", "advertisers", "publishers",
})
_SIGNAL = re.compile(
    r"family=(?P<family>[^;]+);bridges=(?P<bridges>[^;]*);"
    r"edge_score=(?P<score>[^;]+);events=(?P<events>[^;]+);"
    r"roles=(?P<roles>[^;]*);"
)


def _digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _load_trial(player: str, trial: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    root = arena.WORKSPACE / "artifacts" / "code-fly-expansion-v4" / trial
    summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
    if summary.get("player") != player or summary.get("raw_records") != 686:
        raise ValueError(f"{player}_trial_scope_invalid")
    if not summary.get("full_feed_completed") or summary.get("matrix_runtime_input") is not False:
        raise ValueError(f"{player}_trial_not_full_raw_only")
    cards = json.loads((root / "discovery-index.json").read_text(encoding="utf-8"))
    if not isinstance(cards, list) or len(cards) != summary.get("candidate_angles_emitted_unique"):
        raise ValueError(f"{player}_trial_index_invalid")
    return cards, summary


def _metadata(card: dict[str, Any]) -> dict[str, Any]:
    match = _SIGNAL.search(card.get("signal_basis", ""))
    if not match:
        raise ValueError("signal_basis_unparseable")
    family = match.group("family")
    bridges = tuple(part.strip() for part in match.group("bridges").split(",") if part.strip())
    roles = tuple(sorted(part.strip() for part in match.group("roles").split(",") if part.strip()))
    core_entities = tuple(sorted({
        value.strip() for value in card.get("entities", [])
        if isinstance(value, str) and value.strip() and value.strip().casefold() not in _GENERIC_ENTITIES
    }))
    return {
        "family": family,
        "bridges": bridges,
        "roles": roles,
        "core_entities": core_entities[:8],
        "event_count": len(card.get("evidence_groups", [])),
    }


def _signature(meta: dict[str, Any]) -> tuple[Any, ...]:
    return (
        meta["family"],
        meta["bridges"],
        meta["roles"],
        meta["core_entities"],
    )


def _representatives(player: str, cards: list[dict[str, Any]]) -> dict[tuple[Any, ...], dict[str, Any]]:
    groups: dict[tuple[Any, ...], list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for card in cards:
        meta = _metadata(card)
        groups[_signature(meta)].append((card, meta))
    output: dict[tuple[Any, ...], dict[str, Any]] = {}
    for signature, items in groups.items():
        card, meta = max(
            items,
            key=lambda row: (
                float(row[0].get("confidence", 0.0)),
                len(row[0].get("evidence_groups", [])),
                row[0].get("discovery_id", ""),
            ),
        )
        output[signature] = {
            "player": player,
            "cluster_size": len(items),
            "metadata": meta,
            "card": card,
        }
    return output


def _sample(reps: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rep in reps:
        buckets[rep["family"]].append(rep)
    for family in buckets:
        buckets[family].sort(key=lambda item: item["sample_key"])
    selected: list[dict[str, Any]] = []
    families = sorted(buckets)
    while len(selected) < min(limit, len(reps)):
        progressed = False
        for family in families:
            if buckets[family]:
                selected.append(buckets[family].pop(0))
                progressed = True
                if len(selected) >= limit:
                    break
        if not progressed:
            break
    return selected


def replay(code_trial: str, fly_trial: str, name: str, sample_size: int = 100) -> dict[str, Any]:
    if type(sample_size) is not int or sample_size < 1:
        raise ValueError("sample_size_invalid")
    if not name or any(ch not in "abcdefghijklmnopqrstuvwxyz0123456789-" for ch in name):
        raise ValueError("invalid_name")
    dest = arena.WORKSPACE / "artifacts" / "code-fly-expansion-v4" / name
    if dest.exists():
        raise ValueError("quality_probe_exists_choose_fresh_name")
    code_cards, code_summary = _load_trial("code", code_trial)
    fly_cards, fly_summary = _load_trial("fly", fly_trial)
    if code_summary["feed_sha256"] != fly_summary["feed_sha256"]:
        raise ValueError("feed_mismatch")

    by_player = {
        "code": _representatives("code", code_cards),
        "fly": _representatives("fly", fly_cards),
    }
    merged: dict[tuple[Any, ...], dict[str, Any]] = {}
    for player, representatives in by_player.items():
        for signature, item in representatives.items():
            row = merged.setdefault(signature, {
                "signature": list(signature),
                "players": [],
                "cards": {},
                "cluster_sizes": {},
            })
            row["players"].append(player)
            row["cards"][player] = item["card"]
            row["cluster_sizes"][player] = item["cluster_size"]

    compact: list[dict[str, Any]] = []
    for signature, row in merged.items():
        preferred = row["cards"].get("code") or row["cards"]["fly"]
        meta = _metadata(preferred)
        compact.append({
            "sample_key": _digest(list(signature)),
            "family": meta["family"],
            "bridges": list(meta["bridges"]),
            "roles": list(meta["roles"]),
            "core_entities": list(meta["core_entities"]),
            "players": sorted(row["players"]),
            "cluster_sizes": row["cluster_sizes"],
            # A shared coarse signature does not imply equal evidence or
            # quality. Keep each player's actual representative for review.
            "cards": row["cards"],
            "angle": preferred["angle"],
            "writer_question": preferred["writer_question"],
            "why_newsworthy": preferred["why_newsworthy"],
            "headlines": [group["summary"] for group in preferred["evidence_groups"]],
            "evidence_record_ids": preferred["evidence_record_ids"],
        })
    compact.sort(key=lambda item: item["sample_key"])
    sampled = _sample(compact, sample_size)
    for index, item in enumerate(sampled, 1):
        item["sample_index"] = index

    dest.mkdir(parents=True)
    arena.save(dest / "representatives.json", compact)
    arena.save(dest / "sample.json", sampled)
    summary = {
        "method": "deterministic_editorial_signature_sampling_v2_per_player_cards",
        "code_trial": code_trial,
        "fly_trial": fly_trial,
        "feed_sha256": code_summary["feed_sha256"],
        "matrix_runtime_input": False,
        "code_emitted_unique": len(code_cards),
        "fly_emitted_unique": len(fly_cards),
        "code_representatives": len(by_player["code"]),
        "fly_representatives": len(by_player["fly"]),
        "union_representatives": len(compact),
        "shared_representatives": sum(1 for item in compact if len(item["players"]) == 2),
        "sample_size": len(sampled),
        "sample_family_counts": dict(sorted(
            (family, sum(1 for item in sampled if item["family"] == family))
            for family in {item["family"] for item in sampled}
        )),
        "semantic_verdicts": None,
        "review_scope": "Review cards[player] separately; compact fields describe the preferred card only. Signature groups are diagnostics, not semantic duplicate verdicts. Family round-robin sampling is not a population precision estimate.",
        "interpretation": "Sampling only; PASS/DUPLICATE/REJECT requires a separate semantic review.",
    }
    arena.save(dest / "summary.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code-trial", required=True)
    parser.add_argument("--fly-trial", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--sample-size", type=int, default=100)
    args = parser.parse_args()
    print(json.dumps(replay(args.code_trial, args.fly_trial, args.name, args.sample_size), ensure_ascii=False))
