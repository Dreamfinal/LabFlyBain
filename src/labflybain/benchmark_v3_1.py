from __future__ import annotations

import json
import platform
import statistics
import time
from pathlib import Path

import numpy
import sklearn

from .code_baseline_v3_1 import (
    RESULT_PATH as CODE_PATH,
    _cusum_routes,
    evaluate_routes,
    load_split_rows,
)
from .common import repo_root, sha256_file, write_json_atomic
from .fly_bio_v3_1 import RESULT_PATH as FLY_PATH, fly_routes
from .reference_labels_v3_1 import OUTPUT_PATH as LABELS_PATH
from .historical_core_v3_1 import CONFIG_PATH as HIST_CONFIG_PATH


DATASET_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "historical-core-v3-1-dataset.json"
)
SPEC_PATH = repo_root() / "experiments" / "LAB-001-market-loom" / "BENCHMARK_SPEC_V3_1.md"
READY_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "historical-core-v3-1-benchmark-ready.json"
)
RESULT_PATH = (
    repo_root()
    / "results"
    / "historical-core-v3-1-local-holdout.json"
)


PINNED_HASHES = {
    "dataset": "229ca1045bf1c6b16051950d400549710daf6811c46fda729c7aeea41577e9ab",
    "labels": "1edaf4fc8e3e762a4937a93dacff3fb1f6eb6d935c5076eacdd58f36df940642",
    "code": "5e2de8d45e899bd6e60be0e3a6eca258c94f5f4b6022620020ab2d8407b6c8bc",
    "fly": "6fd09918a5ede81d14c278e4abe895afa4af5e66eba9894f2d4a2de3b559b19d",
}


def _load(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _verify_pins() -> dict[str, object]:
    actual = {
        "dataset": sha256_file(DATASET_PATH),
        "labels": sha256_file(LABELS_PATH),
        "code": sha256_file(CODE_PATH),
        "fly": sha256_file(FLY_PATH),
    }
    errors = [
        f"{key} hash mismatch"
        for key, expected in PINNED_HASHES.items()
        if actual[key] != expected
    ]
    return {"valid": not errors, "errors": errors, "actual": actual}


def _params() -> tuple[dict[str, float], dict[str, float]]:
    code = _load(CODE_PATH)
    fly = _load(FLY_PATH)
    code_params = {
        key: float(value)
        for key, value in dict(code["CODE_STRONG"]["params"]).items()
    }
    fly_params = {
        key: float(value)
        for key, value in dict(fly["selected"]["params"]).items()
    }
    return code_params, fly_params


def fairness_dry_run() -> dict[str, object]:
    pins = _verify_pins()
    if not pins["valid"]:
        raise ValueError("; ".join(pins["errors"]))
    rows = load_split_rows("tuning")
    code_params, fly_params = _params()
    code_routes = _cusum_routes(rows, **code_params)
    fly_mask = fly_routes(rows, **fly_params)
    errors: list[str] = []
    if len(rows) != 320:
        errors.append("tuning row count is not 320")
    if len(code_routes) != len(rows) or len(fly_mask) != len(rows):
        errors.append("route mask length mismatch")
    if any(len(row.features) != 6 for row in rows):
        errors.append("feature schema is not six numeric features")
    active = sum(row.active for row in rows)
    payload = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_benchmark_ready",
        "benchmark_spec_sha256": sha256_file(SPEC_PATH),
        "pins": pins,
        "dry_run_split": "tuning",
        "rows": len(rows),
        "issuers": len({row.ticker for row in rows}),
        "features_per_tick": 6,
        "active_ticks": active,
        "code_route_mask_length": len(code_routes),
        "fly_route_mask_length": len(fly_mask),
        "holdout_loaded": False,
        "holdout_performance_inspected": False,
        "environment": {
            "python": platform.python_version(),
            "numpy": numpy.__version__,
            "scikit_learn": sklearn.__version__,
        },
        "valid": not errors,
        "errors": errors,
    }
    write_json_atomic(READY_PATH, payload)
    return payload


def _timing(fn, rows, params: dict[str, float], repeats: int = 200) -> dict[str, float]:
    wall_samples: list[float] = []
    cpu_samples: list[float] = []
    for _ in range(repeats):
        w0 = time.perf_counter_ns()
        c0 = time.process_time_ns()
        fn(rows, **params)
        cpu = time.process_time_ns() - c0
        wall = time.perf_counter_ns() - w0
        wall_samples.append(wall / len(rows) / 1_000_000.0)
        cpu_samples.append(cpu / len(rows) / 1_000_000.0)
    wall_samples.sort()
    cpu_samples.sort()
    return {
        "mean_ms_per_tick": statistics.mean(wall_samples),
        "p95_ms_per_tick": wall_samples[int(0.95 * (len(wall_samples) - 1))],
        "mean_cpu_ms_per_tick": statistics.mean(cpu_samples),
        "cpu_ms_per_1000_ticks": statistics.mean(cpu_samples) * 1000.0,
    }


def _require_s70() -> None:
    state = (repo_root() / "current_state.md").read_text(encoding="utf-8")
    if "state_id: S70" not in state or "state: RUNNING" not in state:
        raise RuntimeError("holdout execution is permitted only in S70 RUNNING")


def run_local_holdout() -> dict[str, object]:
    _require_s70()
    ready = _load(READY_PATH)
    if ready.get("valid") is not True or ready.get("holdout_loaded") is not False:
        raise RuntimeError("benchmark-ready manifest is invalid")
    pins = _verify_pins()
    if not pins["valid"]:
        raise ValueError("; ".join(pins["errors"]))

    rows = load_split_rows("holdout")
    code_params, fly_params = _params()
    code_mask = _cusum_routes(rows, **code_params)
    fly_mask = fly_routes(rows, **fly_params)

    code_metrics = evaluate_routes("holdout", rows, code_mask)
    fly_metrics = evaluate_routes("holdout", rows, fly_mask)
    code_timing = _timing(_cusum_routes, rows, code_params)
    fly_timing = _timing(fly_routes, rows, fly_params)

    recall_delta = float(fly_metrics["story_recall"]) - float(code_metrics["story_recall"])
    route_delta = int(fly_metrics["route_count"]) - int(code_metrics["route_count"])
    route_reduction_fraction = (
        (int(code_metrics["route_count"]) - int(fly_metrics["route_count"]))
        / int(code_metrics["route_count"])
        if int(code_metrics["route_count"])
        else 0.0
    )
    payload = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_local_holdout_result",
        "benchmark_scope": "cheap_detector_tranche_only",
        "full_hybrid_verdict_authorized": False,
        "holdout_rows": len(rows),
        "holdout_issuers": len({row.ticker for row in rows}),
        "reference_story_count": code_metrics["story_count"],
        "CODE_STRONG": {
            "params": code_params,
            "metrics": code_metrics,
            "timing": code_timing,
        },
        "FLY_BIO": {
            "params": fly_params,
            "metrics": fly_metrics,
            "timing": fly_timing,
        },
        "paired_summary": {
            "fly_minus_code_story_recall": recall_delta,
            "fly_minus_code_route_count": route_delta,
            "fly_route_reduction_fraction_vs_code": route_reduction_fraction,
            "fly_p95_latency_ratio_vs_code": (
                fly_timing["p95_ms_per_tick"] / code_timing["p95_ms_per_tick"]
                if code_timing["p95_ms_per_tick"]
                else None
            ),
        },
        "local_quality_gate": {
            "fly_recall_ge_0_70": float(fly_metrics["story_recall"]) >= 0.70,
            "fly_recall_loss_vs_code_le_0_10": recall_delta >= -0.10,
        },
        "pins": pins,
        "environment": ready["environment"],
        "evidence_boundary": {
            "parameters_changed_after_holdout": False,
            "semantic_llm_tranche_run": False,
            "full_cost_time_quality_verdict": False,
        },
    }
    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(RESULT_PATH, payload)
    return payload


if __name__ == "__main__":
    print(json.dumps(fairness_dry_run(), indent=2, sort_keys=True))
