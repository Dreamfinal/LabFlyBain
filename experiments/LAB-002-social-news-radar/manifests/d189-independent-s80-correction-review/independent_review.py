from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any

REVIEWED_COMMIT = "200d4a5f98e0cc55a0ee34fff1aa9dc19bcdb061"
D185_COMMIT = "8330f86"
D186_ANALYSIS_SHA = "050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c"
MASTER = 0x00000000D120A11A
CPU_LIMIT = 600.0
RSS_LIMIT = 67_108_864
BATCHES = ("A", "B")
OPPS = 448 * 256
MASK64 = (1 << 64) - 1
M = 0xD2B74407B1CE6E93
E = 0xCA5A826395121157
S = 0x9E3779B97F4A7C15
O = 0xBF58476D1CE4E5B9
R = 0x94D049BB133111EB

PINS = {
    "A": {
        "visible_sha": "d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830",
        "truth_sha": "e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712",
        "run_sha": "e1c0f73e91599d4779d744698a0451b881122c4f3434d92fe22da925ab76b21b",
    },
    "B": {
        "visible_sha": "3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d",
        "truth_sha": "688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff",
        "run_sha": "a60c70a22e3286f1269a0521f610969d4613b4f0df05e2964b485f19dfaff94f",
    },
}

COUNT_KEYS = (
    "requested",
    "delivered",
    "denied",
    "requested_target_hits",
    "on_time_delivered_targets",
    "late_targets",
    "missed_targets",
    "false_requests",
    "false_deliveries",
    "premature_requests",
    "duplicate_requests",
    "wrong_group_requests",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def exact(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def mix(x: int) -> int:
    x = (x + S) & MASK64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return (z ^ (z >> 31)) & MASK64


def draw_index(family: int, draw: int, batch_index: int, slot: int) -> tuple[int, int]:
    ordinal = 16 * batch_index + slot
    retry = 0
    threshold = (1 << 64) % 16
    while True:
        address = (
            MASTER
            ^ ((family + 1) * M)
            ^ ((draw + 1) * E)
            ^ (8 * S)
            ^ (ordinal * O)
            ^ (retry * R)
        ) & MASK64
        raw = mix(address)
        if raw >= threshold:
            return raw % 16, raw
        retry += 1


def replay(actions: bytes, target: dict[str, Any] | None) -> dict[str, int]:
    if len(actions) != 256:
        raise ValueError("ACTION_LENGTH")
    requested = delivered = denied = 0
    first_qualifying = False
    requested_hit = delivered_hit = False
    late = False
    false_requests = premature = duplicate = wrong_group = 0

    for tick, value in enumerate(actions):
        if value == 255:
            continue
        if not 0 <= value < 16:
            raise ValueError("ACTION_VALUE")
        requested += 1
        if delivered < 8:
            delivered += 1
            accepted = True
        else:
            denied += 1
            accepted = False

        qualifies = (
            target is not None
            and value == target["target_group"]
            and target["first_sufficient_tick"] <= tick <= target["deadline_tick"]
        )
        first = qualifies and not first_qualifying
        if qualifies:
            requested_hit = True
            if not first_qualifying:
                first_qualifying = True
        elif target is not None and value == target["target_group"] and tick < target["first_sufficient_tick"]:
            premature += 1
        elif target is not None and value != target["target_group"]:
            wrong_group += 1

        if not first:
            false_requests += 1
        if accepted and first:
            delivered_hit = True
        elif accepted and target is not None and value == target["target_group"] and tick > target["deadline_tick"]:
            late = True
        if qualifies and not first:
            duplicate += 1

    false_deliveries = delivered - int(delivered_hit)
    if requested != delivered + denied:
        raise ValueError("REQUEST_CONSERVATION")
    return {
        "requested": requested,
        "delivered": delivered,
        "denied": denied,
        "requested_target_hits": int(requested_hit),
        "on_time_delivered_targets": int(delivered_hit),
        "late_targets": int(late),
        "missed_targets": int(target is not None) - int(delivered_hit),
        "false_requests": false_requests,
        "false_deliveries": false_deliveries,
        "premature_requests": premature,
        "duplicate_requests": duplicate,
        "wrong_group_requests": wrong_group,
    }


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def pair_table(code: list[int], fly: list[int]) -> dict[str, Any]:
    both = sum(c == 1 and f == 1 for c, f in zip(code, fly))
    neither = sum(c == 0 and f == 0 for c, f in zip(code, fly))
    b = sum(c == 0 and f == 1 for c, f in zip(code, fly))
    c = sum(c == 1 and f == 0 for c, f in zip(code, fly))
    n = b + c
    if n == 0:
        p = Fraction(1, 1)
    else:
        p = min(
            Fraction(1, 1),
            Fraction(2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)), 2**n),
        )
    return {
        "both_hit": both,
        "neither_hit": neither,
        "fly_only_hits_b": b,
        "code_only_hits_c": c,
        "mcnemar": exact(p),
    }


def load_and_score(evaluator_root: Path, suffix: str, errors: list[str]) -> dict[str, Any]:
    root = evaluator_root / "LAB002-V2-D180" / suffix
    visible = (root / "contestant/observations.jsonl").read_bytes()
    truth_raw = (root / "evaluator/truth-sidecar.jsonl").read_bytes()
    run_raw = (
        evaluator_root / "LAB002-V2-D181" / f"{suffix}-actions-resources.json"
    ).read_bytes()

    for label, raw, wanted in (
        ("VISIBLE", visible, PINS[suffix]["visible_sha"]),
        ("TRUTH", truth_raw, PINS[suffix]["truth_sha"]),
        ("RUN", run_raw, PINS[suffix]["run_sha"]),
    ):
        if digest(raw) != wanted:
            errors.append(f"{suffix}_{label}_SHA")

    truths = [json.loads(line) for line in truth_raw.splitlines()]
    run = json.loads(run_raw)
    if len(truths) != 448 or len(run.get("runs", [])) != 448:
        errors.append(f"{suffix}_COUNT")

    records = []
    for ordinal, (truth, rr) in enumerate(zip(truths, run["runs"])):
        if truth.get("presentation_ordinal") != ordinal or rr.get("ordinal") != ordinal:
            errors.append(f"{suffix}_ORDINAL_{ordinal}")
        item = {"truth": truth}
        for policy in ("code", "fly"):
            action_bytes = bytes.fromhex(rr[policy]["actions_hex"])
            if digest(action_bytes) != rr[policy].get("action_sha256"):
                errors.append(f"{suffix}_ACTION_SHA_{ordinal}_{policy}")
            item[policy] = replay(action_bytes, truth.get("target"))
            resource = rr[policy]["resource"]
            if resource["process_cpu_seconds"] > CPU_LIMIT:
                errors.append(f"{suffix}_CPU_{ordinal}_{policy}")
            if resource["peak_rss_bytes"] > RSS_LIMIT:
                errors.append(f"{suffix}_RSS_{ordinal}_{policy}")
            if resource.get("exit_code") != 0 or resource.get("affinity_mask") != 1:
                errors.append(f"{suffix}_RESOURCE_{ordinal}_{policy}")
            if not resource.get("identity", {}).get("is_app_container"):
                errors.append(f"{suffix}_IDENTITY_{ordinal}_{policy}")
        records.append(item)
    return {"run": run, "records": records}


def aggregate(batch: dict[str, Any], policy: str) -> dict[str, Any]:
    records = batch["records"]
    counts = {key: sum(row[policy][key] for row in records) for key in COUNT_KEYS}
    vectors = {}
    for family in range(7):
        v = [None] * 16
        for row in records:
            truth = row["truth"]
            if truth["family_index"] == family and truth["role"] == "positive":
                v[truth["episode_index"]] = row[policy]["on_time_delivered_targets"]
        if any(x is None for x in v):
            raise ValueError("PAIR_VECTOR")
        vectors[family] = [int(x) for x in v]
    return {
        "counts": counts,
        "recall": Fraction(counts["on_time_delivered_targets"], 112),
        "route": Fraction(counts["delivered"], OPPS),
        "false_per_1000": Fraction(1000 * counts["false_requests"], OPPS),
        "vectors": vectors,
    }


def nearest(values: list[Fraction], rank: int) -> Fraction:
    return sorted(values)[rank - 1]


def review(review_root: Path, evaluator_root: Path) -> dict[str, Any]:
    errors: list[str] = []
    head = git(review_root, "rev-parse", "HEAD")
    clean_before = git(review_root, "status", "--porcelain") == ""
    if head != REVIEWED_COMMIT:
        errors.append("REVIEWED_COMMIT")
    if not clean_before:
        errors.append("WORKTREE_NOT_CLEAN_BEFORE")

    d186_dir = (
        review_root
        / "experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis"
    )
    analysis_raw = (d186_dir / "analysis.json").read_bytes()
    committed = json.loads(analysis_raw)
    checkpoint = json.loads((d186_dir / "checkpoint.json").read_bytes())
    worktree_analysis_sha = digest(analysis_raw)
    blob_raw = subprocess.check_output(
        ["git", "show", f"{REVIEWED_COMMIT}:experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/analysis.json"],
        cwd=review_root,
    )
    blob_analysis_sha = digest(blob_raw)
    canonical_analysis_sha = digest(canonical(committed))
    if worktree_analysis_sha != D186_ANALYSIS_SHA:
        if blob_analysis_sha == D186_ANALYSIS_SHA and canonical_analysis_sha == D186_ANALYSIS_SHA:
            errors.append("D186_ANALYSIS_WORKTREE_EOL_PIN")
        else:
            errors.append("D186_ANALYSIS_SHA")
    if checkpoint.get("analysis_sha256") != D186_ANALYSIS_SHA:
        errors.append("D186_CHECKPOINT_SHA")
    if checkpoint.get("continuation_disposition") != "INCONCLUSIVE":
        errors.append("D186_CHECKPOINT_DISPOSITION")

    scientific_diff = git(
        review_root,
        "diff",
        "--name-only",
        f"{D185_COMMIT}..{REVIEWED_COMMIT}",
        "--",
        "src",
        "scripts",
        "tests",
        "data",
    )
    if scientific_diff:
        errors.append("D185_D186_SCIENTIFIC_DIFF")

    scientific_errors: list[str] = []
    batch = {s: load_and_score(evaluator_root, s, scientific_errors) for s in BATCHES}
    errors.extend(scientific_errors)
    agg = {
        s: {p: aggregate(batch[s], p) for p in ("code", "fly")}
        for s in BATCHES
    }

    for s in BATCHES:
        for p in ("code", "fly"):
            c = committed["batch_results"][s][p]
            if agg[s][p]["counts"] != c["counts"]:
                errors.append(f"{s}_{p}_COUNTS")
            if exact(agg[s][p]["recall"]) != c["macro_recall"]["exact"]:
                errors.append(f"{s}_{p}_RECALL")
            if exact(agg[s][p]["route"]) != c["route_fraction"]["exact"]:
                errors.append(f"{s}_{p}_ROUTE")
            if exact(agg[s][p]["false_per_1000"]) != c["false_requests_per_1000"]["exact"]:
                errors.append(f"{s}_{p}_FALSE_RATE")

    pooled = {}
    for p in ("code", "fly"):
        counts = {k: agg["A"][p]["counts"][k] + agg["B"][p]["counts"][k] for k in COUNT_KEYS}
        pooled[p] = {
            "counts": counts,
            "recall": Fraction(counts["on_time_delivered_targets"], 224),
            "route": Fraction(counts["delivered"], 2 * OPPS),
        }
        if counts != committed["pooled_results"][p]["counts"]:
            errors.append(f"POOLED_{p}_COUNTS")
        if exact(pooled[p]["recall"]) != committed["pooled_results"][p]["macro_recall"]["exact"]:
            errors.append(f"POOLED_{p}_RECALL")
        if exact(pooled[p]["route"]) != committed["pooled_results"][p]["route_fraction"]["exact"]:
            errors.append(f"POOLED_{p}_ROUTE")

    pooled_diff = pooled["fly"]["recall"] - pooled["code"]["recall"]
    if exact(pooled_diff) != committed["pooled_results"]["fly_minus_code_macro_recall"]["exact"]:
        errors.append("POOLED_DIFF")

    hit_vectors = {
        s: {
            f: {p: agg[s][p]["vectors"][f] for p in ("code", "fly")}
            for f in range(7)
        }
        for s in BATCHES
    }
    pooled_draws = []
    family_draws = {f: [] for f in range(7)}
    first_raw = None
    first_index = None
    for d in range(10_000):
        family_values = []
        for f in range(7):
            delta = 0
            for bi, s in enumerate(BATCHES):
                for j in range(16):
                    idx, raw = draw_index(f, d, bi, j)
                    if d == 0 and f == 0 and bi == 0 and j == 0:
                        first_raw, first_index = raw, idx
                    delta += hit_vectors[s][f]["fly"][idx] - hit_vectors[s][f]["code"][idx]
            value = Fraction(delta, 32)
            family_values.append(value)
            family_draws[f].append(value)
        pooled_draws.append(sum(family_values, Fraction(0, 1)) / 7)

    pooled_ci = [nearest(pooled_draws, 250), nearest(pooled_draws, 9750)]
    if [exact(x) for x in pooled_ci] != [
        x["exact"] for x in committed["bootstrap"]["pooled_ci_95"]
    ]:
        errors.append("BOOTSTRAP_CI")
    ordered_hash = digest(canonical([exact(x) for x in pooled_draws]))
    if ordered_hash != committed["bootstrap"]["pooled_draws_sha256"]:
        errors.append("BOOTSTRAP_DRAW_HASH")
    if first_raw != 0xF6A05D9AAB2F1902 or first_index != 2:
        errors.append("BOOTSTRAP_GOLDEN")

    guard_failures = []
    positive_families = 0
    family_checks = []
    low_rank = math.ceil((0.05 / 14) * 10_000)
    high_rank = math.ceil((1 - 0.05 / 14) * 10_000)
    for f in range(7):
        batch_diffs = {}
        for s in BATCHES:
            batch_diffs[s] = Fraction(
                sum(hit_vectors[s][f]["fly"]) - sum(hit_vectors[s][f]["code"]),
                16,
            )
        code_pool = hit_vectors["A"][f]["code"] + hit_vectors["B"][f]["code"]
        fly_pool = hit_vectors["A"][f]["fly"] + hit_vectors["B"][f]["fly"]
        pooled_family_diff = Fraction(sum(fly_pool) - sum(code_pool), 32)
        if pooled_family_diff > 0:
            positive_families += 1
        guard = (
            batch_diffs["A"] <= Fraction(-1, 10)
            or batch_diffs["B"] <= Fraction(-1, 10)
            or pooled_family_diff <= Fraction(-1, 10)
        )
        if guard:
            guard_failures.append(f"F{f+1}")
        bonf = [nearest(family_draws[f], low_rank), nearest(family_draws[f], high_rank)]
        table = pair_table(code_pool, fly_pool)
        committed_family = committed["family_results"][f]
        if exact(pooled_family_diff) != committed_family["pooled"]["fly_minus_code_recall"]["exact"]:
            errors.append(f"FAMILY_{f+1}_DIFF")
        if [exact(x) for x in bonf] != [
            x["exact"] for x in committed_family["pooled"]["bonferroni_99_286_ci"]
        ]:
            errors.append(f"FAMILY_{f+1}_CI")
        ct = committed_family["pooled"]["paired_table"]
        if table["fly_only_hits_b"] != ct["fly_only_hits_b"] or table["code_only_hits_c"] != ct["code_only_hits_c"]:
            errors.append(f"FAMILY_{f+1}_PAIR")
        if table["mcnemar"] != ct["mcnemar_two_sided"]["exact"]:
            errors.append(f"FAMILY_{f+1}_MCNEMAR")
        if guard != committed_family["family_guard_failed"]:
            errors.append(f"FAMILY_{f+1}_GUARD")
        family_checks.append(
            {
                "family": f"F{f+1}",
                "pooled_difference": exact(pooled_family_diff),
                "guard_failed": guard,
                "mcnemar": table["mcnemar"],
            }
        )

    batch_diff = {
        s: agg[s]["fly"]["recall"] - agg[s]["code"]["recall"]
        for s in BATCHES
    }
    route_gap = {
        s: abs(agg[s]["fly"]["route"] - agg[s]["code"]["route"])
        for s in BATCHES
    }
    a_gates = {
        "condition_A_frozen_matched_Code9_Fly1": True,
        "pooled_fly_minus_code_recall_ge_0_05": pooled_diff >= Fraction(1, 20),
        "pooled_ci_lower_gt_0_05": pooled_ci[0] > Fraction(1, 20),
        "batch_A_recall_difference_gt_0": batch_diff["A"] > 0,
        "batch_B_recall_difference_gt_0": batch_diff["B"] > 0,
        "batch_A_route_gap_le_0_005": route_gap["A"] <= Fraction(1, 200),
        "batch_B_route_gap_le_0_005": route_gap["B"] <= Fraction(1, 200),
        "at_least_5_of_7_pooled_family_differences_gt_0": positive_families >= 5,
        "no_family_guard_failure": not guard_failures,
        "validity_and_resource_gates": not scientific_errors,
    }
    a_pass = all(a_gates.values())
    # The validity gate above is compared before any comparison-only errors are added below.
    committed_gates = dict(committed["condition_A_gates"])
    committed_pass = committed_gates.pop("pass")
    if a_pass != committed_pass:
        errors.append("A_PASS")
    for key, value in a_gates.items():
        if committed_gates.get(key) != value:
            errors.append(f"A_GATE_{key}")

    code_quality = (
        agg["A"]["code"]["recall"] >= agg["A"]["fly"]["recall"]
        and agg["B"]["code"]["recall"] >= agg["B"]["fly"]["recall"]
        and agg["A"]["code"]["route"] <= agg["A"]["fly"]["route"]
        and agg["B"]["code"]["route"] <= agg["B"]["fly"]["route"]
    )
    condition_b = "NOT_MATCHED"
    code_dominates = code_quality and condition_b == "MATCHED"
    disposition = (
        "INVALID"
        if scientific_errors
        else "PROMISING_SYNTHETIC_DIRECTION"
        if a_pass
        else "NO_CONTINUATION"
        if code_dominates
        else "INCONCLUSIVE"
    )
    if committed["condition_B"] != condition_b:
        errors.append("CONDITION_B")
    if committed["dominance"]["code_dominates"] != code_dominates:
        errors.append("DOMINANCE")
    if committed["continuation_disposition"] != disposition:
        errors.append("DISPOSITION")

    clean_after = git(review_root, "status", "--porcelain") == ""
    if not clean_after:
        errors.append("WORKTREE_NOT_CLEAN_AFTER")

    verdict = "PASS_ACCEPT_D188_CORRECTION_AND_D186_S80_ANALYSIS" if not errors else "FAIL_D188_CORRECTION_REVIEW"
    return {
        "schema_version": 1,
        "decision_id": "D-189",
        "reviewed_commit": REVIEWED_COMMIT,
        "reviewed_worktree_analysis_sha256": worktree_analysis_sha,
        "reviewed_git_blob_analysis_sha256": blob_analysis_sha,
        "reviewed_canonical_analysis_sha256": canonical_analysis_sha,
        "scientific_errors": scientific_errors,
        "review_worktree_clean_before": clean_before,
        "review_worktree_clean_after": clean_after,
        "d185_to_reviewed_src_scripts_tests_data_diff": scientific_diff,
        "independent_method": "stdlib-only scoring/bootstrap implementation; D186 analyzer not imported",
        "input_pins_reproduced": not any(
            marker in error
            for error in errors
            for marker in ("VISIBLE_SHA", "TRUTH_SHA", "RUN_SHA")
        ),
        "recomputed": {
            "batch_A_code_recall": exact(agg["A"]["code"]["recall"]),
            "batch_A_fly_recall": exact(agg["A"]["fly"]["recall"]),
            "batch_B_code_recall": exact(agg["B"]["code"]["recall"]),
            "batch_B_fly_recall": exact(agg["B"]["fly"]["recall"]),
            "pooled_code_recall": exact(pooled["code"]["recall"]),
            "pooled_fly_recall": exact(pooled["fly"]["recall"]),
            "pooled_fly_minus_code_recall": exact(pooled_diff),
            "pooled_ci_95": [exact(x) for x in pooled_ci],
            "pooled_bootstrap_draws_sha256": ordered_hash,
            "family_guard_failures": guard_failures,
            "positive_pooled_family_differences": positive_families,
            "condition_A_pass": a_pass,
            "condition_B": condition_b,
            "code_dominates": code_dominates,
            "continuation_disposition": disposition,
            "bootstrap_first_raw_hex": f"0x{first_raw:016x}",
            "bootstrap_first_sample_index": first_index,
            "family_checks": family_checks,
        },
        "errors": errors,
        "verdict": verdict,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--review-root", type=Path, required=True)
    parser.add_argument("--evaluator-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = review(args.review_root.resolve(), args.evaluator_root.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    raw = canonical(result)
    args.output.write_bytes(raw)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["errors"] == [] else 1


if __name__ == "__main__":
    raise SystemExit(main())
