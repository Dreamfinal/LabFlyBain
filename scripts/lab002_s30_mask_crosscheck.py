"""Second independent D124 drop-mask-to-tick cross-check; reads DEV bytes only."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/lab002_s20_dev"
OUT = ROOT / "experiments/LAB-002-social-news-radar/manifests/d133-s30-validation/mask-crosscheck.json"
MASK64 = (1 << 64) - 1
M, E, S, O, R = (0xD2B74407B1CE6E93, 0xCA5A826395121157,
                 0x9E3779B97F4A7C15, 0xBF58476D1CE4E5B9,
                 0x94D049BB133111EB)


def splitmix(value: int) -> int:
    value = (value + S) & MASK64
    value = ((value ^ (value >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    value = ((value ^ (value >> 27)) * 0x94D049BB133111EB) & MASK64
    return (value ^ (value >> 31)) & MASK64


def address(master: int, family: int, slot: int, stream: int, ordinal: int, retry: int = 0) -> int:
    x = (master ^ ((family + 1) * M) ^ ((slot + 1) * E) ^ (stream * S)
         ^ (ordinal * O) ^ (retry * R)) & MASK64
    return splitmix(x)


def uniform(master: int, family: int, slot: int, stream: int, ordinal: int, bound: int) -> int:
    cutoff = (1 << 64) % bound
    retry = 0
    while True:
        value = address(master, family, slot, stream, ordinal, retry)
        if value >= cutoff:
            return value % bound
        retry += 1


def recipe_offsets(family: int, episode_index: int, master: int, slot: int) -> list[int]:
    if episode_index >= 32:
        return []
    if family == 0:
        return [0, 2, 4, 6]
    if family == 1:
        return [0, 5, 10, 15] if episode_index < 16 else [0, 11, 22, 32]
    if family == 2:
        gap = 32 + uniform(master, family, slot, 2, 0, 65)
        return [0, 4, 8, 9 + gap, 11 + gap]
    if family == 3:
        return [0, 2, 4, 6, 8]
    if family == 4:
        return [0, 0, 0, 1, 1, 2, 2, 3]
    if family == 5:
        return [0, 0, 1, 1, 2, 2] if episode_index < 16 else [0, 0, 5, 5, 10, 10]
    if family == 6:
        return [0, 0, 1, 1, 2, 2, 3, 3]
    raise ValueError("family out of range")


def run() -> dict:
    observations_path = DATA / "contestant/observations.jsonl"
    sidecar_path = DATA / "evaluator/truth-sidecar.jsonl"
    manifest = json.loads((DATA / "evaluator/manifest.json").read_bytes())
    master = int(manifest["master_seed_hex"], 16)
    rows = [json.loads(line) for line in observations_path.read_bytes().splitlines()]
    sidecars = [json.loads(line) for line in sidecar_path.read_bytes().splitlines()]
    if len(rows) != 114688 or len(sidecars) != 448:
        raise ValueError("DEV shape mismatch")

    mismatches = 0
    by_family = Counter()
    examples = []
    wire_formula_mismatches = 0
    for presentation, sc in enumerate(sidecars):
        family = sc["family_index"]
        episode = sc["episode_index"]
        slot = sc["recipe_slot"]
        start = sc["start_tick"]
        offsets = recipe_offsets(family, episode, master, slot)
        absolute_ticks = [start + offset for offset in offsets]
        # The bit positions in dropped_recipe_indices enumerate records sorted
        # lexicographically by their frozen opaque recipe keys. Map that
        # position back to the original recipe ordinal before selecting ticks.
        key_sorted_ordinals = sorted(
            range(len(absolute_ticks)),
            key=lambda original_ordinal: f"{address(master, family, slot, 3, original_ordinal):016x}",
        )
        expected_missing = [0] * 256
        for sorted_position in sc["dropped_recipe_indices"]:
            original_ordinal = key_sorted_ordinals[sorted_position]
            expected_missing[absolute_ticks[original_ordinal]] += 1

        base = presentation * 256
        for tick in range(256):
            row = rows[base + tick]
            received = sum(row["group_count"])
            expected_coverage = (1000 if received + row["missing_count"] == 0
                                 else (1000 * received) // (received + row["missing_count"]))
            if row["coverage_milli"] != expected_coverage:
                wire_formula_mismatches += 1
            if row["missing_count"] != expected_missing[tick]:
                mismatches += 1
                by_family[f"F{family + 1}"] += 1
                if len(examples) < 10:
                    examples.append({"presentation_ordinal": presentation,
                                     "row_ordinal": base + tick,
                                     "tick": tick,
                                     "wire_missing_count": row["missing_count"],
                                     "mask_derived_missing_count": expected_missing[tick]})

    return {
        "schema_version": 1,
        "decision_id": "D-133",
        "method": "Standalone D124 recipe key/index reconstruction; no S20 or primary S30 validator imports",
        "input_sha256": {
            "observations.jsonl": hashlib.sha256(observations_path.read_bytes()).hexdigest(),
            "truth-sidecar.jsonl": hashlib.sha256(sidecar_path.read_bytes()).hexdigest(),
        },
        "wire_rows": len(rows),
        "sidecar_records": len(sidecars),
        "sorted_mask_to_role_tick_mismatches": mismatches,
        "mismatches_by_family": {f"F{i}": by_family[f"F{i}"] for i in range(1, 8)},
        "wire_internal_coverage_formula_mismatches": wire_formula_mismatches,
        "examples": examples,
        "corpus_modified": False,
        "verdict": "CONFIRMS_S30_MISSINGNESS_BLOCKER" if mismatches else "NO_MASK_TICK_MISMATCH",
    }


if __name__ == "__main__":
    result = run()
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
