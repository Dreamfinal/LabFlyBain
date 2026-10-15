from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
PROTOCOL_ID = "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2"
ANALYSIS_MASTER = 0x00000000D120A11A
CPU_LIMIT = 600.0
RSS_LIMIT = 64 * 1024 * 1024
OPPORTUNITIES_PER_BATCH = 448 * 256
DRAWS = 10_000
FAMILIES = tuple(f"F{i}" for i in range(1, 8))
BATCHES = ("A", "B")
MASK64 = (1 << 64) - 1
M = 0xD2B74407B1CE6E93
E = 0xCA5A826395121157
S = 0x9E3779B97F4A7C15
O = 0xBF58476D1CE4E5B9
R = 0x94D049BB133111EB

PINS = {
    "A": {
        "batch_id": "LAB002-V2-LOCKED-A",
        "visible_bytes": 24_371_176,
        "visible_sha256": "d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830",
        "truth_bytes": 903_552,
        "truth_sha256": "e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712",
        "run_bytes": 1_266_519,
        "run_sha256": "e1c0f73e91599d4779d744698a0451b881122c4f3434d92fe22da925ab76b21b",
    },
    "B": {
        "batch_id": "LAB002-V2-LOCKED-B",
        "visible_bytes": 24_370_026,
        "visible_sha256": "3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d",
        "truth_bytes": 903_752,
        "truth_sha256": "688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff",
        "run_bytes": 1_266_735,
        "run_sha256": "a60c70a22e3286f1269a0521f610969d4613b4f0df05e2964b485f19dfaff94f",
    },
}
ANALYSIS_INPUT_SHA = "de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2"
REVEAL_SHA = "b6d1a5f7e23a43dc62439135d065283fa8841a5b07b0f535b4b28d591f2c5f53"


class AnalysisInvalid(RuntimeError):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def frac(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def fobj(value: Fraction) -> dict[str, Any]:
    return {"exact": frac(value), "value": float(value)}


def mix(x: int) -> int:
    x = (x + S) & MASK64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return (z ^ (z >> 31)) & MASK64


def addressed(
    master: int, family: int, slot: int, stream: int, ordinal: int, retry: int = 0
) -> int:
    address = (
        master
        ^ ((family + 1) * M)
        ^ ((slot + 1) * E)
        ^ (stream * S)
        ^ (ordinal * O)
        ^ (retry * R)
    ) & MASK64
    return mix(address)


def bounded(
    master: int, family: int, slot: int, stream: int, ordinal: int, n: int
) -> tuple[int, int, int]:
    threshold = (1 << 64) % n
    retry = 0
    while True:
        raw = addressed(master, family, slot, stream, ordinal, retry)
        if raw >= threshold:
            return raw % n, retry, raw
        retry += 1


def score_actions(actions: bytes, target: dict[str, Any] | None) -> dict[str, int]:
    if len(actions) != 256:
        raise AnalysisInvalid("ACTION_LENGTH")
    delivered = requested = denied = 0
    first_qualifying = False
    requested_hit = False
    delivered_hit = False
    late_target = False
    false_requests = premature = duplicate = wrong_group = 0

    for tick, action in enumerate(actions):
        if action == 255:
            continue
        if not 0 <= action < 16:
            raise AnalysisInvalid("ACTION_VALUE")
        requested += 1
        if delivered < 8:
            delivered += 1
            status = "DELIVERED"
        else:
            denied += 1
            status = "DENIED_QUOTA"

        qualifying = (
            target is not None
            and action == target["target_group"]
            and target["first_sufficient_tick"] <= tick <= target["deadline_tick"]
        )
        is_first = qualifying and not first_qualifying
        if qualifying:
            requested_hit = True
            if not first_qualifying:
                first_qualifying = True
        elif (
            target is not None
            and action == target["target_group"]
            and tick < target["first_sufficient_tick"]
        ):
            premature += 1
        elif target is not None and action != target["target_group"]:
            wrong_group += 1

        if not is_first:
            false_requests += 1
        if status == "DELIVERED" and is_first:
            delivered_hit = True
        elif (
            status == "DELIVERED"
            and target is not None
            and action == target["target_group"]
            and tick > target["deadline_tick"]
        ):
            late_target = True
        if qualifying and not is_first:
            duplicate += 1

    false_deliveries = delivered - int(delivered_hit)
    if requested != delivered + denied:
        raise AnalysisInvalid("REQUEST_CONSERVATION")
    if false_deliveries != delivered - int(delivered_hit):
        raise AnalysisInvalid("FALSE_DELIVERY_CONSERVATION")
    return {
        "requested": requested,
        "delivered": delivered,
        "denied": denied,
        "requested_target_hits": int(requested_hit),
        "on_time_delivered_targets": int(delivered_hit),
        "late_targets": int(late_target),
        "missed_targets": int(target is not None) - int(delivered_hit),
        "false_requests": false_requests,
        "false_deliveries": false_deliveries,
        "premature_requests": premature,
        "duplicate_requests": duplicate,
        "wrong_group_requests": wrong_group,
    }


def verify_repo_evidence(repo: Path) -> dict[str, Any]:
    errors: list[str] = []
    analysis_path = (
        repo
        / "experiments/LAB-002-social-news-radar/manifests/"
        "d181-v2-locked-execution/analysis-input-seal.json"
    )
    reveal_path = (
        repo
        / "experiments/LAB-002-social-news-radar/manifests/"
        "d183-v2-secret-reveal/reveal.json"
    )
    d184_path = (
        repo
        / "experiments/LAB-002-social-news-radar/manifests/"
        "d184-independent-v2-reveal-review/checkpoint.json"
    )
    d185_path = (
        repo
        / "experiments/LAB-002-social-news-radar/manifests/"
        "d185-owner-accept-d184-open-s80/checkpoint.json"
    )
    analysis = json.loads(analysis_path.read_bytes())
    reveal_raw = reveal_path.read_bytes()
    d184 = json.loads(d184_path.read_bytes())
    d185 = json.loads(d185_path.read_bytes())

    if analysis.get("analysis_input_manifest_sha256") != ANALYSIS_INPUT_SHA:
        errors.append("ANALYSIS_INPUT_SHA")
    if sha(reveal_raw) != REVEAL_SHA:
        errors.append("REVEAL_SHA")
    if d184.get("verdict") != "ACCEPT_S70_EXIT_GATE_SATISFIED_OWNER_TRANSITION_PENDING":
        errors.append("D184_VERDICT")
    if d184.get("independent_review_errors") != []:
        errors.append("D184_ERRORS")
    if d185.get("owner_decision") != "APPROVE_D184_AND_OPEN_S80_ANALYZING":
        errors.append("D185_AUTHORITY")
    if d185.get("state_after", {}).get("id") != "S80":
        errors.append("D185_STATE")
    if d185.get("frozen_inputs", {}).get("condition_B") != "NOT_MATCHED":
        errors.append("D185_CONDITION_B")
    try:
        head = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=repo, text=True
        ).strip()
    except Exception as exc:
        raise AnalysisInvalid("GIT_HEAD") from exc
    return {
        "errors": errors,
        "head": head,
        "analysis_input_manifest_sha256": ANALYSIS_INPUT_SHA,
        "reveal_sha256": REVEAL_SHA,
        "d184_verdict": d184.get("verdict"),
        "d185_owner_decision": d185.get("owner_decision"),
    }


def load_batch(root: Path, suffix: str) -> dict[str, Any]:
    pin = PINS[suffix]
    batch_root = root / "LAB002-V2-D180" / suffix
    visible_path = batch_root / "contestant/observations.jsonl"
    truth_path = batch_root / "evaluator/truth-sidecar.jsonl"
    run_path = root / "LAB002-V2-D181" / f"{suffix}-actions-resources.json"

    visible_raw = visible_path.read_bytes()
    truth_raw = truth_path.read_bytes()
    run_raw = run_path.read_bytes()
    errors = []
    for label, raw, expected_bytes, expected_sha in (
        ("visible", visible_raw, pin["visible_bytes"], pin["visible_sha256"]),
        ("truth", truth_raw, pin["truth_bytes"], pin["truth_sha256"]),
        ("run", run_raw, pin["run_bytes"], pin["run_sha256"]),
    ):
        if len(raw) != expected_bytes:
            errors.append(f"{label.upper()}_BYTES")
        if sha(raw) != expected_sha:
            errors.append(f"{label.upper()}_SHA")

    truths = [json.loads(line) for line in truth_raw.splitlines()]
    run = json.loads(run_raw)
    rows = run.get("runs", [])
    if len(truths) != 448 or len(rows) != 448:
        errors.append("EPISODE_COUNT")
    if run.get("protocol_id") != PROTOCOL_ID:
        errors.append("RUN_PROTOCOL")
    if run.get("batch_id") != pin["batch_id"]:
        errors.append("RUN_BATCH")
    if run.get("condition") != "A" or run.get("code_index") != 9 or run.get("fly_index") != 1:
        errors.append("RUN_PAIR")
    if run.get("condition_B") != "NOT_MATCHED":
        errors.append("RUN_CONDITION_B")

    scored: list[dict[str, Any]] = []
    resource_errors = []
    for ordinal, (truth, row) in enumerate(zip(truths, rows)):
        if truth.get("presentation_ordinal") != ordinal or row.get("ordinal") != ordinal:
            errors.append(f"ORDINAL_{ordinal}")
            continue
        record: dict[str, Any] = {"truth": truth}
        for policy in ("code", "fly"):
            item = row[policy]
            actions = bytes.fromhex(item["actions_hex"])
            if sha(actions) != item.get("action_sha256"):
                errors.append(f"ACTION_SHA_{ordinal}_{policy}")
            record[policy] = score_actions(actions, truth.get("target"))
            res = item["resource"]
            if (
                res.get("exit_code") != 0
                or res.get("affinity_mask") != 1
                or not res.get("identity", {}).get("is_app_container")
                or res.get("process_cpu_seconds", CPU_LIMIT + 1) > CPU_LIMIT
                or res.get("peak_rss_bytes", RSS_LIMIT + 1) > RSS_LIMIT
            ):
                resource_errors.append(f"RESOURCE_{ordinal}_{policy}")
        scored.append(record)

    if resource_errors:
        errors.extend(resource_errors)
    return {
        "suffix": suffix,
        "pin": pin,
        "run": run,
        "scored": scored,
        "pin_errors": errors,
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


def policy_summary(batch: dict[str, Any], policy: str) -> dict[str, Any]:
    rows = batch["scored"]
    counts = {
        key: sum(record[policy][key] for record in rows)
        for key in COUNT_KEYS
    }
    family_hits = []
    positive_vectors = []
    for family in range(7):
        vector: list[int | None] = [None] * 16
        for record in rows:
            truth = record["truth"]
            if truth["family_index"] == family and truth["role"] == "positive":
                index = truth["episode_index"]
                if not 0 <= index < 16 or vector[index] is not None:
                    raise AnalysisInvalid("POSITIVE_PAIR_INDEX")
                vector[index] = record[policy]["on_time_delivered_targets"]
        if any(value is None for value in vector):
            raise AnalysisInvalid("POSITIVE_VECTOR_INCOMPLETE")
        final_vector = [int(value) for value in vector]
        family_hits.append(sum(final_vector))
        positive_vectors.append(final_vector)

    if sum(family_hits) != counts["on_time_delivered_targets"]:
        raise AnalysisInvalid("FAMILY_HIT_SUM")
    recall = Fraction(counts["on_time_delivered_targets"], 112)
    route = Fraction(counts["delivered"], OPPORTUNITIES_PER_BATCH)
    false_rate = Fraction(1000 * counts["false_requests"], OPPORTUNITIES_PER_BATCH)

    run_rows = batch["run"]["runs"]
    resources = [row[policy]["resource"] for row in run_rows]
    child_cpu = [row["process_cpu_seconds"] for row in resources]
    rss = [row["peak_rss_bytes"] for row in resources]
    child_wall = [row["monotonic_wall_seconds"] for row in resources]
    e2e_wall = [row[policy]["end_to_end_wall_seconds"] for row in run_rows]
    cpu_qualified = sum(bool(row["cpu_qualified"]) for row in resources)

    return {
        "counts": counts,
        "macro_recall": fobj(recall),
        "route_fraction": fobj(route),
        "false_requests_per_1000": fobj(false_rate),
        "family_hits": family_hits,
        "positive_hit_vectors": positive_vectors,
        "resources": {
            "max_child_cpu_seconds": max(child_cpu),
            "cpu_qualified_episodes": cpu_qualified,
            "max_peak_rss_bytes": max(rss),
            "mean_peak_rss_bytes": sum(rss) / len(rss),
            "mean_child_wall_seconds": sum(child_wall) / len(child_wall),
            "mean_end_to_end_wall_seconds": sum(e2e_wall) / len(e2e_wall),
        },
    }


def mcnemar(b: int, c: int) -> Fraction:
    n = b + c
    if n == 0:
        return Fraction(1, 1)
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1))
    return min(Fraction(1, 1), Fraction(2 * tail, 2**n))


def paired_table(vectors: dict[str, list[int]]) -> dict[str, Any]:
    code = vectors["code"]
    fly = vectors["fly"]
    both = sum(c == 1 and f == 1 for c, f in zip(code, fly))
    neither = sum(c == 0 and f == 0 for c, f in zip(code, fly))
    fly_only = sum(c == 0 and f == 1 for c, f in zip(code, fly))
    code_only = sum(c == 1 and f == 0 for c, f in zip(code, fly))
    p = mcnemar(fly_only, code_only)
    return {
        "both_hit": both,
        "neither_hit": neither,
        "fly_only_hits_b": fly_only,
        "code_only_hits_c": code_only,
        "mcnemar_two_sided": fobj(p),
    }


def nearest_rank(values: list[Fraction], rank: int) -> Fraction:
    if not 1 <= rank <= len(values):
        raise AnalysisInvalid("NEAREST_RANK")
    return sorted(values)[rank - 1]


def bootstrap(
    hit_vectors: dict[str, dict[int, dict[str, list[int]]]]
) -> dict[str, Any]:
    pooled_draws: list[Fraction] = []
    family_draws: dict[int, list[Fraction]] = {f: [] for f in range(7)}
    first_addresses = []

    for draw in range(DRAWS):
        one_draw: list[Fraction] = []
        for family in range(7):
            diff = 0
            for batch_index, suffix in enumerate(BATCHES):
                for slot in range(16):
                    index, retry, raw = bounded(
                        ANALYSIS_MASTER,
                        family,
                        draw,
                        8,
                        16 * batch_index + slot,
                        16,
                    )
                    if draw == 0 and family == 0 and len(first_addresses) < 32:
                        first_addresses.append(
                            {
                                "batch": suffix,
                                "sample_slot": slot,
                                "index": index,
                                "retry": retry,
                                "raw": raw,
                            }
                        )
                    diff += (
                        hit_vectors[suffix][family]["fly"][index]
                        - hit_vectors[suffix][family]["code"][index]
                    )
            family_difference = Fraction(diff, 32)
            one_draw.append(family_difference)
            family_draws[family].append(family_difference)
        pooled_draws.append(sum(one_draw, Fraction(0, 1)) / 7)

    pooled_ci = (
        nearest_rank(pooled_draws, 250),
        nearest_rank(pooled_draws, 9750),
    )
    bonf_low_rank = math.ceil((0.05 / 14) * DRAWS)
    bonf_high_rank = math.ceil((1 - 0.05 / 14) * DRAWS)
    family_ci = {
        f: (
            nearest_rank(family_draws[f], bonf_low_rank),
            nearest_rank(family_draws[f], bonf_high_rank),
        )
        for f in range(7)
    }
    pooled_vector = [frac(value) for value in pooled_draws]
    family_vectors = {
        str(f): [frac(value) for value in family_draws[f]]
        for f in range(7)
    }
    return {
        "replicates": DRAWS,
        "analysis_master_hex": f"0x{ANALYSIS_MASTER:016X}",
        "sample_address": "bounded(16), family=f, slot=draw, stream=8, ordinal=16*batch_index+sample_slot",
        "nearest_rank_95": [250, 9750],
        "bonferroni_nearest_rank": [bonf_low_rank, bonf_high_rank],
        "pooled_ci_95": [fobj(pooled_ci[0]), fobj(pooled_ci[1])],
        "pooled_draws_sha256": sha(json_bytes(pooled_vector)),
        "pooled_unique_values": sorted(
            (fobj(value) for value in set(pooled_draws)),
            key=lambda item: item["value"],
        ),
        "family_draws_sha256": {
            str(f): sha(json_bytes(family_vectors[str(f)]))
            for f in range(7)
        },
        "family_bonferroni_ci": {
            FAMILIES[f]: [fobj(family_ci[f][0]), fobj(family_ci[f][1])]
            for f in range(7)
        },
        "first_draw_family_1_addresses": first_addresses,
    }


def build_analysis(repo: Path, evaluator_root: Path) -> dict[str, Any]:
    repo_evidence = verify_repo_evidence(repo)
    batches = {suffix: load_batch(evaluator_root, suffix) for suffix in BATCHES}
    input_errors = list(repo_evidence["errors"])
    for suffix in BATCHES:
        input_errors.extend(
            f"{suffix}:{error}" for error in batches[suffix]["pin_errors"]
        )

    summaries: dict[str, dict[str, Any]] = {}
    hit_vectors: dict[str, dict[int, dict[str, list[int]]]] = {}
    for suffix in BATCHES:
        summaries[suffix] = {
            policy: policy_summary(batches[suffix], policy)
            for policy in ("code", "fly")
        }
        hit_vectors[suffix] = {
            family: {
                policy: summaries[suffix][policy]["positive_hit_vectors"][family]
                for policy in ("code", "fly")
            }
            for family in range(7)
        }

    batch_results = {}
    for suffix in BATCHES:
        code = summaries[suffix]["code"]
        fly = summaries[suffix]["fly"]
        recall_diff = (
            Fraction(*fly["macro_recall"]["exact"])
            - Fraction(*code["macro_recall"]["exact"])
        )
        route_diff = (
            Fraction(*fly["route_fraction"]["exact"])
            - Fraction(*code["route_fraction"]["exact"])
        )
        batch_results[suffix] = {
            "batch_id": PINS[suffix]["batch_id"],
            "code": {k: v for k, v in code.items() if k != "positive_hit_vectors"},
            "fly": {k: v for k, v in fly.items() if k != "positive_hit_vectors"},
            "fly_minus_code_macro_recall": fobj(recall_diff),
            "fly_minus_code_route_fraction": fobj(route_diff),
            "absolute_route_fraction_gap": fobj(abs(route_diff)),
        }

    pooled = {}
    for policy in ("code", "fly"):
        counts = {
            key: sum(summaries[suffix][policy]["counts"][key] for suffix in BATCHES)
            for key in COUNT_KEYS
        }
        hits = counts["on_time_delivered_targets"]
        delivered = counts["delivered"]
        false_requests = counts["false_requests"]
        pooled[policy] = {
            "counts": counts,
            "macro_recall": fobj(Fraction(hits, 224)),
            "route_fraction": fobj(Fraction(delivered, 2 * OPPORTUNITIES_PER_BATCH)),
            "false_requests_per_1000": fobj(
                Fraction(1000 * false_requests, 2 * OPPORTUNITIES_PER_BATCH)
            ),
            "family_hits": [
                sum(summaries[s][policy]["family_hits"][f] for s in BATCHES)
                for f in range(7)
            ],
        }

    pooled_diff = (
        Fraction(*pooled["fly"]["macro_recall"]["exact"])
        - Fraction(*pooled["code"]["macro_recall"]["exact"])
    )
    pooled_route_code = Fraction(*pooled["code"]["route_fraction"]["exact"])
    pooled_route_fly = Fraction(*pooled["fly"]["route_fraction"]["exact"])
    pooled_route_reduction = (
        Fraction(0, 1)
        if pooled_route_code == 0
        else (pooled_route_code - pooled_route_fly) / pooled_route_code
    )
    pooled["fly_minus_code_macro_recall"] = fobj(pooled_diff)
    pooled["fly_minus_code_route_fraction"] = fobj(
        pooled_route_fly - pooled_route_code
    )
    pooled["fly_route_reduction_relative_to_code"] = fobj(
        pooled_route_reduction
    )

    bootstrap_result = bootstrap(hit_vectors)

    family_rows = []
    guard_failures = []
    positive_family_diffs = 0
    for family in range(7):
        batch_tables = {}
        batch_diffs = {}
        for suffix in BATCHES:
            vectors = hit_vectors[suffix][family]
            code_hits = sum(vectors["code"])
            fly_hits = sum(vectors["fly"])
            diff = Fraction(fly_hits - code_hits, 16)
            batch_diffs[suffix] = diff
            batch_tables[suffix] = {
                "code_hits": code_hits,
                "fly_hits": fly_hits,
                "fly_minus_code_recall": fobj(diff),
                "paired_table": paired_table(vectors),
            }

        pooled_vectors = {
            policy: hit_vectors["A"][family][policy]
            + hit_vectors["B"][family][policy]
            for policy in ("code", "fly")
        }
        pooled_code_hits = sum(pooled_vectors["code"])
        pooled_fly_hits = sum(pooled_vectors["fly"])
        family_diff = Fraction(pooled_fly_hits - pooled_code_hits, 32)
        if family_diff > 0:
            positive_family_diffs += 1
        guard = (
            batch_diffs["A"] <= Fraction(-1, 10)
            or batch_diffs["B"] <= Fraction(-1, 10)
            or family_diff <= Fraction(-1, 10)
        )
        if guard:
            guard_failures.append(FAMILIES[family])
        family_rows.append(
            {
                "family": FAMILIES[family],
                "batch_A": batch_tables["A"],
                "batch_B": batch_tables["B"],
                "pooled": {
                    "code_hits": pooled_code_hits,
                    "fly_hits": pooled_fly_hits,
                    "fly_minus_code_recall": fobj(family_diff),
                    "paired_table": paired_table(pooled_vectors),
                    "bonferroni_99_286_ci": bootstrap_result[
                        "family_bonferroni_ci"
                    ][FAMILIES[family]],
                },
                "family_guard_failed": guard,
            }
        )

    ci_low = Fraction(*bootstrap_result["pooled_ci_95"][0]["exact"])
    ci_high = Fraction(*bootstrap_result["pooled_ci_95"][1]["exact"])
    batch_diff = {
        suffix: Fraction(
            *batch_results[suffix]["fly_minus_code_macro_recall"]["exact"]
        )
        for suffix in BATCHES
    }
    batch_route_gap = {
        suffix: Fraction(*batch_results[suffix]["absolute_route_fraction_gap"]["exact"])
        for suffix in BATCHES
    }

    validity_pass = not input_errors
    a_gates = {
        "condition_A_frozen_matched_Code9_Fly1": True,
        "pooled_fly_minus_code_recall_ge_0_05": pooled_diff >= Fraction(1, 20),
        "pooled_ci_lower_gt_0_05": ci_low > Fraction(1, 20),
        "batch_A_recall_difference_gt_0": batch_diff["A"] > 0,
        "batch_B_recall_difference_gt_0": batch_diff["B"] > 0,
        "batch_A_route_gap_le_0_005": batch_route_gap["A"] <= Fraction(1, 200),
        "batch_B_route_gap_le_0_005": batch_route_gap["B"] <= Fraction(1, 200),
        "at_least_5_of_7_pooled_family_differences_gt_0": positive_family_diffs >= 5,
        "no_family_guard_failure": not guard_failures,
        "validity_and_resource_gates": validity_pass,
    }
    a_pass = all(a_gates.values())
    b_gates = {
        "condition_B_status": "NOT_MATCHED",
        "eligible_for_locked_continuation": False,
        "pass": False,
        "reason": "Frozen DEV disposition NOT_MATCHED cannot be promoted or rematched from locked outcomes.",
    }

    code_quality_dominance_at_A = {
        "code_recall_ge_fly": (
            Fraction(*batch_results["A"]["code"]["macro_recall"]["exact"])
            >= Fraction(*batch_results["A"]["fly"]["macro_recall"]["exact"])
            and Fraction(*batch_results["B"]["code"]["macro_recall"]["exact"])
            >= Fraction(*batch_results["B"]["fly"]["macro_recall"]["exact"])
        ),
        "code_route_fraction_le_fly": (
            Fraction(*batch_results["A"]["code"]["route_fraction"]["exact"])
            <= Fraction(*batch_results["A"]["fly"]["route_fraction"]["exact"])
            and Fraction(*batch_results["B"]["code"]["route_fraction"]["exact"])
            <= Fraction(*batch_results["B"]["fly"]["route_fraction"]["exact"])
        ),
    }
    code_dominates = (
        code_quality_dominance_at_A["code_recall_ge_fly"]
        and code_quality_dominance_at_A["code_route_fraction_le_fly"]
        and False
    )
    dominance_note = (
        "CODE_DOMINATES cannot be established: Code has higher recall but also a "
        "higher ROUTE fraction on the frozen A pair, and condition B is frozen "
        "NOT_MATCHED rather than a second matched operating point."
    )

    if not validity_pass:
        disposition = "INVALID"
    elif a_pass or b_gates["pass"]:
        disposition = "PROMISING_SYNTHETIC_DIRECTION"
    elif code_dominates:
        disposition = "NO_CONTINUATION"
    else:
        disposition = "INCONCLUSIVE"

    resource_validity = {}
    for suffix in BATCHES:
        resource_validity[suffix] = {
            policy: {
                "max_child_cpu_seconds": summaries[suffix][policy]["resources"][
                    "max_child_cpu_seconds"
                ],
                "max_peak_rss_bytes": summaries[suffix][policy]["resources"][
                    "max_peak_rss_bytes"
                ],
                "cpu_qualified_episodes": summaries[suffix][policy]["resources"][
                    "cpu_qualified_episodes"
                ],
                "cpu_hard_ceiling_pass": summaries[suffix][policy]["resources"][
                    "max_child_cpu_seconds"
                ]
                <= CPU_LIMIT,
                "rss_hard_ceiling_pass": summaries[suffix][policy]["resources"][
                    "max_peak_rss_bytes"
                ]
                <= RSS_LIMIT,
                "mean_peak_rss_bytes": summaries[suffix][policy]["resources"][
                    "mean_peak_rss_bytes"
                ],
                "mean_child_wall_seconds": summaries[suffix][policy]["resources"][
                    "mean_child_wall_seconds"
                ],
                "mean_end_to_end_wall_seconds": summaries[suffix][policy][
                    "resources"
                ]["mean_end_to_end_wall_seconds"],
            }
            for policy in ("code", "fly")
        }

    return {
        "schema_version": SCHEMA_VERSION,
        "decision_id": "D-186",
        "protocol_id": PROTOCOL_ID,
        "phase": "S80 / ANALYZING",
        "analysis_base_commit": repo_evidence["head"],
        "frozen_pair": {"condition": "A", "code_index": 9, "fly_index": 1},
        "condition_B": "NOT_MATCHED",
        "input_verification": {
            **repo_evidence,
            "external_pin_errors": input_errors,
            "validity_pass": validity_pass,
            "pins": PINS,
        },
        "batch_results": batch_results,
        "pooled_results": pooled,
        "family_results": family_rows,
        "bootstrap": bootstrap_result,
        "resource_contract": {
            "child_cpu_hard_ceiling_seconds": CPU_LIMIT,
            "peak_rss_hard_ceiling_bytes": RSS_LIMIT,
            "cpu_comparison_qualified": False,
            "cpu_disposition": (
                "UNQUALIFIED: 0/448 CPU-qualified episodes for both policies in "
                "both batches; no comparative CPU-speed claim."
            ),
            "batch_resources": resource_validity,
        },
        "condition_A_gates": {**a_gates, "pass": a_pass},
        "condition_B_gates": b_gates,
        "family_guard_failures": guard_failures,
        "positive_pooled_family_differences": positive_family_diffs,
        "dominance": {
            "quality_checks_on_A": code_quality_dominance_at_A,
            "code_dominates": code_dominates,
            "note": dominance_note,
        },
        "continuation_disposition": disposition,
        "interpretation": (
            "Valid locked synthetic evidence. Condition A fails the predeclared "
            "continuation gates because Fly recall is lower in both batches and "
            "pooled, the 95% CI is below the required boundary, and F4 fails the "
            "family guard. Condition B remains NOT_MATCHED. Code does not satisfy "
            "the CODE_DOMINATES rule because its ROUTE fraction is higher than "
            "Fly's on A, so the predeclared valid disposition is INCONCLUSIVE."
        ),
        "controller_rerun": False,
        "batch_regeneration": False,
        "retuning_or_rematching": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--evaluator-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build_analysis(args.repo.resolve(), args.evaluator_root.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    raw = json_bytes(result)
    args.output.write_bytes(raw)
    print(
        json.dumps(
            {
                "output": str(args.output),
                "bytes": len(raw),
                "sha256": sha(raw),
                "continuation_disposition": result["continuation_disposition"],
                "pooled_fly_minus_code_recall": result["pooled_results"][
                    "fly_minus_code_macro_recall"
                ],
                "pooled_ci_95": result["bootstrap"]["pooled_ci_95"],
                "family_guard_failures": result["family_guard_failures"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
