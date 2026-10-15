"""LAB-002 S60 shared DEVELOPMENT harness and measurement readiness.

S60 does not retune or select contestants.  It replays the already-frozen
Protocol V1 operating point A (Code 9 / Fly 1) through one shared causal
AppContainer harness and proves byte/input/resource parity before S70.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time
from typing import Mapping

from lab002_code_s40 import (
    CodeRunnerPool,
    S40ChildProcess,
    S40Invalid,
    code_configs,
    consumer_source as code_consumer_source,
    encode_actions,
)
from lab002_fly_s50 import (
    fly_configs,
    consumer_source as fly_consumer_source,
)
from lab002_synthetic_isolation import _clear_private_state
from lab002_synthetic_s20 import decode_tape


FROZEN_CODE_RESULT_SHA256 = "5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3"
FROZEN_FLY_RESULT_SHA256 = "96870c12cbcadcc816cfdb47f59428e6417a0e9b9a87b108b01da06a3e46c9b5"
FROZEN_CODE_SELECTION_SHA256 = "428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e"
FROZEN_FLY_SELECTION_SHA256 = "0e5b6c38fd035cc898105277dc22994319830f046568cedae276f6f97e8f4305"
FROZEN_A_CODE_INDEX = 9
FROZEN_A_FLY_INDEX = 1
FROZEN_B_DISPOSITION = "NOT_MATCHED"


class S60Invalid(ValueError):
    pass


@dataclass(frozen=True)
class FrozenPair:
    code_index: int
    fly_index: int
    code_action_hashes: tuple[str, ...]
    fly_action_hashes: tuple[str, ...]


@dataclass(frozen=True)
class DevTape:
    ordinal: int
    tape: bytes
    tape_sha256: str


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_dev_tapes(root: Path) -> tuple[DevTape, ...]:
    """Load contestant-visible DEV tapes without evaluator truth."""
    base = root / "data/processed/lab002_s20_dev/contestant"
    observations = (base / "observations.jsonl").read_bytes()
    manifest = json.loads((base / "manifest.json").read_bytes())
    entries = manifest.get("episodes", [])
    lines = observations.splitlines(keepends=True)
    if len(entries) != 448 or len(lines) != 448 * 256:
        raise S60Invalid("DEV_CORPUS_SHAPE")
    tapes = []
    for ordinal, entry in enumerate(entries):
        if entry.get("presentation_ordinal") != ordinal or entry.get("ticks") != 256:
            raise S60Invalid("DEV_MANIFEST_ORDER")
        tape = b"".join(lines[ordinal * 256:(ordinal + 1) * 256])
        digest = sha256(tape)
        if digest != entry.get("sha256"):
            raise S60Invalid("DEV_TAPE_SHA")
        tapes.append(DevTape(ordinal, tape, digest))
    return tuple(tapes)


def load_frozen_pair(root: Path) -> FrozenPair:
    code_path = root / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"
    fly_path = root / "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json"
    code_raw = code_path.read_bytes()
    fly_raw = fly_path.read_bytes()
    if sha256(code_raw) != FROZEN_CODE_RESULT_SHA256:
        raise S60Invalid("FROZEN_CODE_RESULT_SHA")
    if sha256(fly_raw) != FROZEN_FLY_RESULT_SHA256:
        raise S60Invalid("FROZEN_FLY_RESULT_SHA")
    code = json.loads(code_raw)
    fly = json.loads(fly_raw)
    if code.get("deterministic_selection_sha256") != FROZEN_CODE_SELECTION_SHA256:
        raise S60Invalid("FROZEN_CODE_SELECTION_SHA")
    if fly.get("deterministic_selection_sha256") != FROZEN_FLY_SELECTION_SHA256:
        raise S60Invalid("FROZEN_FLY_SELECTION_SHA")
    a = fly.get("dev_comparator_dispositions", {}).get("A", {})
    b = fly.get("dev_comparator_dispositions", {}).get("B", {})
    if (
        a.get("disposition") != "MATCHED"
        or a.get("code_index") != FROZEN_A_CODE_INDEX
        or a.get("fly_index") != FROZEN_A_FLY_INDEX
    ):
        raise S60Invalid("FROZEN_A_PAIR")
    if b.get("disposition") != FROZEN_B_DISPOSITION:
        raise S60Invalid("FROZEN_B_DISPOSITION")
    if code.get("code_pareto_frontier_indices") != [9, 10, 17]:
        raise S60Invalid("FROZEN_CODE_FRONTIER")
    return FrozenPair(
        code_index=FROZEN_A_CODE_INDEX,
        fly_index=FROZEN_A_FLY_INDEX,
        code_action_hashes=tuple(code["configurations"][FROZEN_A_CODE_INDEX]["episode_action_sha256"]),
        fly_action_hashes=tuple(fly["configurations"][FROZEN_A_FLY_INDEX]["episode_action_sha256"]),
    )
class SharedRunnerPool(CodeRunnerPool):
    """Use the immutable S40 AppContainer mechanics after one shared validation."""

    def run_prevalidated(
        self, lane: int, tape: bytes, source: str
    ) -> tuple[list[int | str], dict]:
        if lane not in (0, 1):
            raise ValueError("lane must be 0 or 1")
        rows = tape.splitlines(keepends=True)
        if len(rows) != 256:
            raise S60Invalid("TAPE_ROWS")
        path = self._owner.app_data[lane]
        _clear_private_state(path)
        child = None
        actions: list[int | str] = []
        consumed = bytearray()
        try:
            child = S40ChildProcess(
                self._owner.sids[lane],
                self._owner.sid_texts[lane],
                self._owner.runtime,
                source,
                path,
            )
            for tick, row in enumerate(rows):
                action = child.release_and_receive(tick, row)
                if not (
                    action == "SKIP"
                    or (type(action) is int and 0 <= action < 16)
                ):
                    raise S60Invalid("CHILD_ACTION")
                actions.append(action)
                consumed.extend(row)
            resources = child.finish()
            child.close()
            child = None
        finally:
            if child is not None:
                child.abort()
                child.close()
            _clear_private_state(path)
        if bytes(consumed) != tape:
            raise S60Invalid("CONSUMED_TAPE_MISMATCH")
        resources = dict(resources)
        resources["input_sha256"] = sha256(tape)
        resources["consumed_sha256"] = sha256(consumed)
        resources["lane"] = lane
        return actions, resources


def _measure_encoder(tape: bytes) -> dict:
    wall0 = time.perf_counter_ns()
    cpu0 = time.process_time_ns()
    decoded = decode_tape(tape)
    cpu1 = time.process_time_ns()
    wall1 = time.perf_counter_ns()
    if len(decoded) != 256:
        raise S60Invalid("ENCODER_ROWS")
    return {
        "encoder_cpu_seconds": (cpu1 - cpu0) / 1_000_000_000,
        "encoder_wall_seconds": (wall1 - wall0) / 1_000_000_000,
        "encoder_started_perf_counter_ns": wall0,
        "encoder_finished_perf_counter_ns": wall1,
    }


def _timed_child(runner: SharedRunnerPool, lane: int, tape: bytes, source: str):
    actions, resource = runner.run_prevalidated(lane, tape, source)
    return actions, resource, time.perf_counter_ns()


def run_shared_episode(
    runner: SharedRunnerPool,
    tape: bytes,
    code_source: str,
    fly_source: str,
    *,
    code_lane: int,
    fly_lane: int,
) -> dict:
    if {code_lane, fly_lane} != {0, 1}:
        raise S60Invalid("LANE_ASSIGNMENT")
    wall0 = time.perf_counter_ns()
    encoder = _measure_encoder(tape)
    tape_sha = sha256(tape)
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_code = pool.submit(_timed_child, runner, code_lane, tape, code_source)
        f_fly = pool.submit(_timed_child, runner, fly_lane, tape, fly_source)
        code_actions, code_resource, code_done = f_code.result()
        fly_actions, fly_resource, fly_done = f_fly.result()
    wall_done = max(code_done, fly_done)
    for name, resource in (("code", code_resource), ("fly", fly_resource)):
        if resource["input_sha256"] != tape_sha or resource["consumed_sha256"] != tape_sha:
            raise S60Invalid("INPUT_PARITY_"+name.upper())
        if resource["affinity_mask"] != 1:
            raise S60Invalid("AFFINITY_"+name.upper())
        if resource["process_cpu_seconds"] > 0.1:
            raise S60Invalid("CPU_CEILING_"+name.upper())
        if resource["peak_rss_bytes"] > 67108864:
            raise S60Invalid("RSS_CEILING_"+name.upper())
    return {
        "tape_sha256": tape_sha,
        "encoder": encoder,
        "code": {
            "lane": code_lane,
            "action_sha256": sha256(encode_actions(code_actions)),
            "resource": code_resource,
            "end_to_end_cpu_seconds": (
                encoder["encoder_cpu_seconds"] + code_resource["process_cpu_seconds"]
            ),
            "end_to_end_wall_seconds": (code_done - wall0) / 1_000_000_000,
        },
        "fly": {
            "lane": fly_lane,
            "action_sha256": sha256(encode_actions(fly_actions)),
            "resource": fly_resource,
            "end_to_end_cpu_seconds": (
                encoder["encoder_cpu_seconds"] + fly_resource["process_cpu_seconds"]
            ),
            "end_to_end_wall_seconds": (fly_done - wall0) / 1_000_000_000,
        },
        "pair_wall_seconds": (wall_done - wall0) / 1_000_000_000,
    }
def frozen_sources() -> tuple[str, str]:
    return (
        code_consumer_source(code_configs()[FROZEN_A_CODE_INDEX]),
        fly_consumer_source(fly_configs()[FROZEN_A_FLY_INDEX]),
    )


def summarize_runs(runs: list[dict]) -> dict:
    if not runs:
        raise S60Invalid("NO_RUNS")
    policies = {}
    for policy in ("code", "fly"):
        resources = [r[policy]["resource"] for r in runs]
        e2e_cpu = [r[policy]["end_to_end_cpu_seconds"] for r in runs]
        e2e_wall = [r[policy]["end_to_end_wall_seconds"] for r in runs]
        qualified = [r["cpu_qualified"] for r in resources]
        policies[policy] = {
            "episodes": len(runs),
            "max_child_cpu_seconds": max(r["process_cpu_seconds"] for r in resources),
            "max_peak_rss_bytes": max(r["peak_rss_bytes"] for r in resources),
            "max_child_wall_seconds": max(r["monotonic_wall_seconds"] for r in resources),
            "max_end_to_end_cpu_seconds": max(e2e_cpu),
            "max_end_to_end_wall_seconds": max(e2e_wall),
            "cpu_qualified_episodes": sum(bool(x) for x in qualified),
            "all_one_core": all(r["affinity_mask"] == 1 for r in resources),
            "all_input_consumed_hash_match": all(
                r["input_sha256"] == r["consumed_sha256"] for r in resources
            ),
            "all_appcontainer": all(r["identity"]["is_app_container"] for r in resources),
        }
    parity = {
        "all_tape_sha_equal": all(
            r["code"]["resource"]["input_sha256"] == r["fly"]["resource"]["input_sha256"]
            for r in runs
        ),
        "all_consumed_sha_equal": all(
            r["code"]["resource"]["consumed_sha256"] == r["fly"]["resource"]["consumed_sha256"]
            for r in runs
        ),
    }
    cpu_comparison_qualified = (
        policies["code"]["cpu_qualified_episodes"] == len(runs)
        and policies["fly"]["cpu_qualified_episodes"] == len(runs)
    )
    return {
        "runs": len(runs),
        "policies": policies,
        "parity": parity,
        "cpu_comparison_qualified": cpu_comparison_qualified,
        "cpu_comparison_note": (
            "QUALIFIED" if cpu_comparison_qualified
            else "UNQUALIFIED: frozen Protocol V1 forbids comparative CPU claims"
        ),
    }
