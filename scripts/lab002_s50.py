"""LAB-002 S50 Fly-inspired-32 one-pass DEVELOPMENT runner."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lab002_fly_s50 import (  # noqa: E402
    FlyRunnerPool,
    aggregate_config,
    consumer_source,
    encode_actions,
    fly_configs,
    freeze_comparators,
    load_dev_corpus,
    select_winner,
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def git(*args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=ROOT, input=input_bytes, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout


def current_head() -> str:
    return git("rev-parse", "HEAD").decode("ascii").strip()


def verify_plan(plan: dict) -> None:
    if plan.get("schema_version") != 1 or plan.get("phase") != "S50 / FLY_READY":
        raise RuntimeError("RUN_PLAN_SCHEMA")
    if plan.get("policy") != "Fly-inspired-32" or plan.get("development_evaluations") != 32:
        raise RuntimeError("RUN_PLAN_POLICY")
    implementation_commit = plan.get("implementation_commit")
    if not isinstance(implementation_commit, str) or len(implementation_commit) < 7:
        raise RuntimeError("RUN_PLAN_IMPLEMENTATION_COMMIT")
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", implementation_commit, "HEAD"],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if ancestor.returncode != 0:
        raise RuntimeError("RUN_PLAN_IMPLEMENTATION_NOT_ANCESTOR")
    tracked = git("status", "--porcelain", "--untracked-files=no").decode("utf-8")
    if tracked.strip():
        raise RuntimeError("TRACKED_WORKTREE_NOT_CLEAN")
    for item in plan.get("implementation_files", []):
        path = item["path"]
        blob = git("cat-file", "blob", f"HEAD:{path}")
        if (
            len(blob) != item["bytes"]
            or sha(blob) != item["sha256"]
            or blob_sha1(blob) != item["git_blob_sha1"]
        ):
            raise RuntimeError("IMPLEMENTATION_PIN_MISMATCH:" + path)
        work = (ROOT / path).read_bytes()
        clean_id = git(
            "hash-object", f"--path={path}", "--stdin", input_bytes=work
        ).decode("ascii").strip()
        if clean_id != item["git_blob_sha1"]:
            raise RuntimeError("IMPLEMENTATION_WORKTREE_MISMATCH:" + path)
    for item in plan.get("development_files", []):
        payload = (ROOT / item["path"]).read_bytes()
        if len(payload) != item["bytes"] or sha(payload) != item["sha256"]:
            raise RuntimeError("DEVELOPMENT_PIN_MISMATCH:" + item["path"])
    code_pin = plan.get("frozen_code_result", {})
    code_path = ROOT / code_pin.get("path", "")
    payload = code_path.read_bytes()
    if len(payload) != code_pin.get("bytes") or sha(payload) != code_pin.get("sha256"):
        raise RuntimeError("FROZEN_CODE_RESULT_PIN_MISMATCH")
    code = json.loads(payload)
    if (
        code.get("winner_index") != 17
        or code.get("code_pareto_frontier_indices") != [9, 10, 17]
        or code.get("deterministic_selection_sha256")
        != "428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e"
    ):
        raise RuntimeError("FROZEN_CODE_RESULT_CONTENT")
def _resource_summary(rows: list[dict]) -> dict:
    if not rows:
        raise RuntimeError("NO_RESOURCE_ROWS")
    return {
        "episodes": len(rows),
        "max_process_cpu_seconds": max(r["process_cpu_seconds"] for r in rows),
        "max_peak_rss_bytes": max(r["peak_rss_bytes"] for r in rows),
        "max_monotonic_wall_seconds": max(r["monotonic_wall_seconds"] for r in rows),
        "cpu_qualified_episodes": sum(bool(r["cpu_qualified"]) for r in rows),
        "all_one_core": all(r.get("affinity_mask") == 1 for r in rows),
        "all_input_consumed_hash_match": all(
            r.get("input_sha256") == r.get("consumed_sha256") for r in rows
        ),
    }


def evaluate_once(plan: dict) -> dict:
    verify_plan(plan)
    episodes = load_dev_corpus(ROOT)
    configs = fly_configs()
    code_result = json.loads((ROOT / plan["frozen_code_result"]["path"]).read_bytes())
    code_rows = code_result["configurations"]
    code_frontier = code_result["code_pareto_frontier_indices"]
    rows = []
    total_children = 0
    with FlyRunnerPool() as runner, ThreadPoolExecutor(max_workers=2) as pool:
        isolation = runner.isolation_summary
        for config in configs:
            source = consumer_source(config)
            actions_by_episode = [None] * len(episodes)
            episode_hashes = [None] * len(episodes)
            resources = [None] * len(episodes)
            for base in range(0, len(episodes), 2):
                submitted = []
                for lane, ordinal in enumerate(range(base, min(base + 2, len(episodes)))):
                    submitted.append((
                        ordinal,
                        pool.submit(
                            runner.run_episode,
                            lane,
                            episodes[ordinal].tape,
                            source,
                        ),
                    ))
                for ordinal, future in submitted:
                    actions, resource = future.result()
                    encoded = encode_actions(actions)
                    actions_by_episode[ordinal] = actions
                    episode_hashes[ordinal] = sha(encoded)
                    resources[ordinal] = resource
                    total_children += 1
            if any(x is None for x in actions_by_episode + episode_hashes + resources):
                raise RuntimeError("PARALLEL_EPISODE_JOIN_INCOMPLETE")
            metrics = aggregate_config(episodes, actions_by_episode)
            combined = b"".join(bytes.fromhex(h) for h in episode_hashes)
            row = {
                "index": config.index,
                "tuple": {
                    "eta": config.eta,
                    "decay_milli": config.decay_milli,
                    "beta": config.beta,
                    "novelty_weight": config.novelty_weight,
                    "theta": config.theta,
                },
                **metrics,
                "episode_action_sha256": episode_hashes,
                "combined_episode_action_hashes_sha256": sha(combined),
                "resource_summary": _resource_summary(resources),
            }
            rows.append(row)
            print(
                f"Fly-32 {config.index:02d}/31 "
                f"objective={metrics['development_objective']:.12f} "
                f"recall={metrics['macro_recall']:.6f} "
                f"route={metrics['route_fraction']:.6f}",
                file=sys.stderr,
                flush=True,
            )
    winner = select_winner(rows)
    comparators = freeze_comparators(code_rows, code_frontier, rows)
    deterministic = {
        "schema_version": 1,
        "phase": "S50 / FLY_READY",
        "policy": "Fly-inspired-32",
        "implementation_commit": plan["implementation_commit"],
        "execution_commit": current_head(),
        "development_observations_sha256": next(
            x["sha256"] for x in plan["development_files"]
            if x["path"].endswith("contestant/observations.jsonl")
        ),
        "development_truth_sha256": next(
            x["sha256"] for x in plan["development_files"]
            if x["path"].endswith("evaluator/truth-sidecar.jsonl")
        ),
        "frozen_code_result_sha256": plan["frozen_code_result"]["sha256"],
        "frozen_code_winner_index": code_result["winner_index"],
        "frozen_code_pareto_frontier_indices": list(code_frontier),
        "configurations_evaluated": 32,
        "episodes_per_configuration": 448,
        "fresh_child_runs": total_children,
        "winner_index": winner,
        "winner_tuple": rows[winner]["tuple"],
        "winner_metrics": {
            key: rows[winner][key] for key in (
                "macro_recall_fraction", "macro_recall",
                "route_fraction_exact", "route_fraction",
                "false_requests_per_1000",
                "development_objective_exact", "development_objective",
                "requested", "delivered", "denied",
                "on_time_delivered_targets", "false_requests", "false_deliveries",
                "family_scores",
            )
        },
        "dev_comparator_dispositions": comparators,
        "configurations": [
            {key: row[key] for key in (
                "index", "tuple", "macro_recall_fraction", "macro_recall",
                "route_fraction_exact", "route_fraction",
                "false_requests_per_1000",
                "development_objective_exact", "development_objective",
                "requested", "delivered", "denied",
                "on_time_delivered_targets", "false_requests", "false_deliveries",
                "family_scores", "episode_action_sha256",
                "combined_episode_action_hashes_sha256",
            )}
            for row in rows
        ],
    }
    deterministic_bytes = json.dumps(
        deterministic, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return {
        **deterministic,
        "deterministic_selection_sha256": sha(deterministic_bytes),
        "isolation": isolation,
        "resource_summaries": [
            {"index": row["index"], **row["resource_summary"]} for row in rows
        ],
        "resource_note": (
            "S50 records hard-ceiling evidence; comparative Code/Fly "
            "resource qualification remains an S60 duty."
        ),
        "code_recalibrated_or_rerun": False,
        "locked_data_generated_or_inspected": False,
    }


def write_atomic(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temp, path)


def isolation_smoke() -> dict:
    config = fly_configs()[0]
    empty = {
        "coverage_milli": 1000,
        "elapsed_ticks": 1,
        "group_count": [0] * 16,
        "group_intensity_milli": [0] * 16,
        "missing_count": 0,
        "schema": "lab002.synthetic.obs.v1",
        "tick": 0,
    }
    lines = []
    for tick in range(256):
        row = dict(empty)
        row["tick"] = tick
        row["elapsed_ticks"] = min(256, tick + 1)
        lines.append(
            json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
            + b"\n"
        )
    tape = b"".join(lines)
    source = consumer_source(config)
    with FlyRunnerPool() as runner, ThreadPoolExecutor(max_workers=2) as pool:
        f0 = pool.submit(runner.run_episode, 0, tape, source)
        f1 = pool.submit(runner.run_episode, 1, tape, source)
        actions0, resources0 = f0.result()
        actions1, resources1 = f1.result()
        isolation = runner.isolation_summary
    encoded0 = encode_actions(actions0)
    encoded1 = encode_actions(actions1)
    return {
        "all_skip": all(action == "SKIP" for action in actions0 + actions1),
        "action_count_per_lane": [len(actions0), len(actions1)],
        "lane_action_sha256": [sha(encoded0), sha(encoded1)],
        "lane_actions_equal": actions0 == actions1,
        "resources": [resources0, resources1],
        "isolation": isolation,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("smoke")
    run = sub.add_parser("evaluate")
    run.add_argument("--plan", required=True)
    run.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "smoke":
        result = isolation_smoke()
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if (
            result["all_skip"]
            and result["lane_actions_equal"]
            and result["action_count_per_lane"] == [256, 256]
        ) else 2
    plan = json.loads(Path(args.plan).read_bytes())
    result = evaluate_once(plan)
    write_atomic(Path(args.output), result)
    print(json.dumps({
        "winner_index": result["winner_index"],
        "winner_tuple": result["winner_tuple"],
        "winner_objective": result["winner_metrics"]["development_objective"],
        "A": result["dev_comparator_dispositions"]["A"],
        "B": result["dev_comparator_dispositions"]["B"],
        "selection_sha256": result["deterministic_selection_sha256"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
