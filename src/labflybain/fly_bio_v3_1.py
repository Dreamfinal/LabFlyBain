from __future__ import annotations

import itertools
import json
import math
import statistics
import time
from pathlib import Path
from typing import Sequence

from .code_baseline_v3_1 import TickRow, evaluate_routes, load_split_rows
from .common import repo_root, sha256_file, write_json_atomic


TOPOLOGY_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "flywire-v783-lplc2-gf.json"
)
SPEC_PATH = repo_root() / "experiments" / "LAB-001-market-loom" / "FLY_SPEC_V3_1.md"
RESULT_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "historical-core-v3-1-fly-freeze.json"
)


def relu(value: float) -> float:
    return max(0.0, float(value))


def topology_constants() -> tuple[float, float, float]:
    payload = json.loads(TOPOLOGY_PATH.read_text(encoding="utf-8"))
    targets = list(payload["dnp01"].values())
    if len(targets) != 2:
        raise ValueError("expected two DNp01 targets")
    counts = sorted(float(row["signed_synapses"]) for row in targets)
    total = float(payload["population"]["total_signed_synapses"])
    if sum(counts) != total:
        raise ValueError("FlyWire manifest synapse totals do not reconcile")
    return counts[0], counts[1], total


def fly_routes(
    rows: Sequence[TickRow],
    *,
    global_excitatory_gain: float,
    global_inhibitory_gain: float,
    state_decay: float,
    normalization_constant: float,
    route_threshold: float,
) -> list[bool]:
    gf_a_syn, gf_b_syn, total_syn = topology_constants()
    states: dict[str, float] = {}
    routes: list[bool] = []
    for row in rows:
        f = row.features
        activity = relu(f[0]) + 0.5 * relu(f[1])
        growth = relu(f[2])
        acceleration = relu(f[3])
        source = relu(f[4]) + relu(f[5])
        contraction = relu(-f[2]) + 0.5 * relu(-f[3]) + relu(-f[5])
        arm_mean = (activity + growth + acceleration + source) / 4.0

        lplc2 = relu(
            global_excitatory_gain * arm_mean
            - global_inhibitory_gain * contraction
        )
        gf_a = lplc2 * gf_a_syn
        gf_b = lplc2 * gf_b_syn
        gf_population = math.sqrt(gf_a * gf_a + gf_b * gf_b) / total_syn
        drive = gf_population / (normalization_constant + gf_population)

        previous = states.get(row.ticker, 0.0)
        state = state_decay * previous + drive
        states[row.ticker] = state
        routes.append(bool(row.active and state >= route_threshold))
    return routes


def tune_fly() -> dict[str, object]:
    tuning_rows = load_split_rows("tuning")
    if len(tuning_rows) != 320:
        raise ValueError("expected 320 tuning rows")

    thresholds = (0.1,0.2,0.3,0.4,0.5,0.6,0.8,1.0,1.2,1.5,2.0,3.0,4.0,5.0,6.0)
    best: dict[str, object] | None = None
    start = time.perf_counter()
    for eg, ig, decay, norm, threshold in itertools.product(
        (0.5,1.0,2.0,4.0),
        (0.0,0.5,1.0,2.0),
        (0.0,0.25,0.5,0.75,0.9),
        (0.25,0.5,1.0,2.0),
        thresholds,
    ):
        params = {
            "global_excitatory_gain": eg,
            "global_inhibitory_gain": ig,
            "state_decay": decay,
            "normalization_constant": norm,
            "route_threshold": threshold,
        }
        routes = fly_routes(tuning_rows, **params)
        metrics = evaluate_routes("tuning", tuning_rows, routes)
        offset = metrics["median_first_route_offset_minutes"]
        offset_key = -float(offset) if offset is not None else -1e9
        key = (
            float(metrics["story_recall"]),
            -float(metrics["route_fraction_all_ticks"]),
            float(metrics["write_story_recall"]),
            offset_key,
        )
        candidate = {
            "params": params,
            "watch_threshold": 0.5 * threshold,
            "tuning_metrics": metrics,
            "_key": key,
        }
        if best is None or key > best["_key"]:
            best = candidate
    assert best is not None
    best.pop("_key", None)
    best["grid_search_seconds"] = time.perf_counter() - start

    # Measure the selected local Fly decision path without holdout.
    samples: list[float] = []
    for _ in range(100):
        t0 = time.perf_counter_ns()
        fly_routes(tuning_rows, **best["params"])
        elapsed = time.perf_counter_ns() - t0
        samples.append(elapsed / len(tuning_rows) / 1_000_000.0)
    samples.sort()
    best["latency"] = {
        "mean_ms_per_tick": statistics.mean(samples),
        "p95_ms_per_tick": samples[int(0.95 * (len(samples) - 1))],
    }

    payload = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_fly_freeze",
        "fly_kind": "FLY_BIO_connectome_constrained_LPLC2_DNp01_abstraction",
        "fly_spec_path": str(SPEC_PATH.relative_to(repo_root())),
        "fly_spec_sha256": sha256_file(SPEC_PATH),
        "topology_manifest_path": str(TOPOLOGY_PATH.relative_to(repo_root())),
        "topology_manifest_sha256": sha256_file(TOPOLOGY_PATH),
        "tuning_rows": len(tuning_rows),
        "holdout_rows_loaded": 0,
        "selected": best,
        "evidence_boundary": {
            "holdout_loaded": False,
            "holdout_performance_inspected": False,
            "per_issuer_parameters": False,
            "market_label_trained_topology": False,
        },
    }
    write_json_atomic(RESULT_PATH, payload)
    return payload


if __name__ == "__main__":
    print(json.dumps(tune_fly(), indent=2, sort_keys=True))
