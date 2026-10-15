"""LAB-002 S60 shared DEV harness / measurement-readiness runner."""
from __future__ import annotations

import argparse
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

from lab002_s60_shared import (  # noqa: E402
    FROZEN_A_CODE_INDEX,
    FROZEN_A_FLY_INDEX,
    FROZEN_B_DISPOSITION,
    SharedRunnerPool,
    frozen_sources,
    load_dev_tapes,
    load_frozen_pair,
    run_shared_episode,
    summarize_runs,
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
    if plan.get("schema_version") != 1 or plan.get("phase") != "S60 / BENCHMARK_READY":
        raise RuntimeError("RUN_PLAN_SCHEMA")
    if plan.get("purpose") != "DEV_SHARED_HARNESS_READINESS":
        raise RuntimeError("RUN_PLAN_PURPOSE")
    if plan.get("episodes") != 448 or plan.get("policies") != ["Code-9", "Fly-1"]:
        raise RuntimeError("RUN_PLAN_SCOPE")
    if plan.get("hybrid_retained") is not False or plan.get("locked_data_authorized") is not False:
        raise RuntimeError("RUN_PLAN_BOUNDARY")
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
    pair = load_frozen_pair(ROOT)
    if pair.code_index != FROZEN_A_CODE_INDEX or pair.fly_index != FROZEN_A_FLY_INDEX:
        raise RuntimeError("FROZEN_PAIR")
def run_full(plan: dict) -> dict:
    verify_plan(plan)
    tapes = load_dev_tapes(ROOT)
    pair = load_frozen_pair(ROOT)
    code_source, fly_source = frozen_sources()
    runs = []
    with SharedRunnerPool() as runner:
        isolation = runner.isolation_summary
        for dev in tapes:
            code_lane = dev.ordinal & 1
            fly_lane = 1 - code_lane
            row = run_shared_episode(
                runner,
                dev.tape,
                code_source,
                fly_source,
                code_lane=code_lane,
                fly_lane=fly_lane,
            )
            if row["code"]["action_sha256"] != pair.code_action_hashes[dev.ordinal]:
                raise RuntimeError(f"CODE_ACTION_REPLAY_{dev.ordinal}")
            if row["fly"]["action_sha256"] != pair.fly_action_hashes[dev.ordinal]:
                raise RuntimeError(f"FLY_ACTION_REPLAY_{dev.ordinal}")
            row["ordinal"] = dev.ordinal
            runs.append(row)
            if dev.ordinal % 32 == 31:
                print(
                    f"S60 DEV shared replay {dev.ordinal + 1:03d}/448",
                    file=sys.stderr,
                    flush=True,
                )
    summary = summarize_runs(runs)
    if not summary["parity"]["all_tape_sha_equal"] or not summary["parity"]["all_consumed_sha_equal"]:
        raise RuntimeError("INPUT_PARITY")
    if any(
        r["code"]["resource"]["process_cpu_seconds"] > 0.1
        or r["fly"]["resource"]["process_cpu_seconds"] > 0.1
        or r["code"]["resource"]["peak_rss_bytes"] > 67108864
        or r["fly"]["resource"]["peak_rss_bytes"] > 67108864
        for r in runs
    ):
        raise RuntimeError("HARD_RESOURCE_CEILING")
    if not all(
        r["code"]["resource"]["identity"]["is_app_container"]
        and r["fly"]["resource"]["identity"]["is_app_container"]
        for r in runs
    ):
        raise RuntimeError("APPCONTAINER_IDENTITY")
    lane_balance = {
        "code_lane_0": sum(r["code"]["lane"] == 0 for r in runs),
        "code_lane_1": sum(r["code"]["lane"] == 1 for r in runs),
        "fly_lane_0": sum(r["fly"]["lane"] == 0 for r in runs),
        "fly_lane_1": sum(r["fly"]["lane"] == 1 for r in runs),
    }
    deterministic = {
        "schema_version": 1,
        "phase": "S60 / BENCHMARK_READY",
        "purpose": "DEV_SHARED_HARNESS_READINESS",
        "execution_commit": current_head(),
        "implementation_commit": plan["implementation_commit"],
        "policies": ["Code-9", "Fly-1"],
        "frozen_pair": {
            "condition": "A",
            "code_index": pair.code_index,
            "fly_index": pair.fly_index,
            "condition_B": FROZEN_B_DISPOSITION,
        },
        "episodes": 448,
        "fresh_child_runs": 896,
        "lane_balance": lane_balance,
        "summary": summary,
        "measurement_contract": {
            "encoder": "canonical decode_tape measured once before both children",
            "encoder_cpu_clock": "time.process_time_ns",
            "encoder_wall_clock": "time.perf_counter_ns",
            "child_cpu": "GetProcessTimes launch-through-exit from inherited AppContainer runner",
            "child_wall": "monotonic child launch-through-exit from inherited AppContainer runner",
            "end_to_end_cpu": "encoder_cpu_seconds + child_process_cpu_seconds",
            "end_to_end_wall": "encoder start through each child completion",
            "peak_rss": "whole child peak working set",
            "cpu_qualification": "qualified only when >=20 positive steps and positive-step GCD <1ms",
        },
        "isolation": isolation,
        "code_source_sha256": sha(code_source.encode("utf-8")),
        "fly_source_sha256": sha(fly_source.encode("utf-8")),
        "runs": runs,
        "hybrid_retained": False,
        "locked_data_generated_or_inspected": False,
    }
    det_bytes = json.dumps(deterministic, sort_keys=True, separators=(",", ":")).encode()
    return {
        **deterministic,
        "deterministic_harness_sha256": sha(det_bytes),
    }


def synthetic_smoke() -> dict:
    rows = []
    for tick in range(256):
        row = {
            "coverage_milli": 1000,
            "elapsed_ticks": min(256, tick + 1),
            "group_count": [0] * 16,
            "group_intensity_milli": [0] * 16,
            "missing_count": 0,
            "schema": "lab002.synthetic.obs.v1",
            "tick": tick,
        }
        rows.append(json.dumps(row, sort_keys=True, separators=(",", ":")).encode() + b"\n")
    tape = b"".join(rows)
    code_source, fly_source = frozen_sources()
    with SharedRunnerPool() as runner:
        first = run_shared_episode(
            runner, tape, code_source, fly_source, code_lane=0, fly_lane=1
        )
        second = run_shared_episode(
            runner, tape, code_source, fly_source, code_lane=1, fly_lane=0
        )
        isolation = runner.isolation_summary
    return {
        "lane_swap_runs": [first, second],
        "summary": summarize_runs([first, second]),
        "isolation": isolation,
    }
def write_atomic(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temp, path)


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("smoke")
    run = sub.add_parser("run")
    run.add_argument("--plan", required=True)
    run.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "smoke":
        result = synthetic_smoke()
        print(json.dumps(result, indent=2, sort_keys=True))
        ok = (
            result["summary"]["parity"]["all_tape_sha_equal"]
            and result["summary"]["parity"]["all_consumed_sha_equal"]
            and result["summary"]["policies"]["code"]["all_one_core"]
            and result["summary"]["policies"]["fly"]["all_one_core"]
        )
        return 0 if ok else 2
    plan = json.loads(Path(args.plan).read_bytes())
    result = run_full(plan)
    write_atomic(Path(args.output), result)
    print(json.dumps({
        "episodes": result["episodes"],
        "fresh_child_runs": result["fresh_child_runs"],
        "lane_balance": result["lane_balance"],
        "summary": result["summary"],
        "deterministic_harness_sha256": result["deterministic_harness_sha256"],
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
