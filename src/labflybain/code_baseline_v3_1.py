from __future__ import annotations

import csv
import itertools
import json
import math
import statistics
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Sequence

from sklearn.ensemble import HistGradientBoostingClassifier

from .common import repo_root, write_json_atomic
from .poc_v2 import FEATURE_NAMES
from .reference_labels_v3_1 import OUTPUT_PATH as REFERENCE_LABELS_PATH


FEATURE_ROOT = repo_root() / "data" / "processed" / "historical-core-v3-1" / "features"
RESULT_PATH = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "historical-core-v3-1-code-baseline.json"
)
SCALED_FEATURE_NAMES = tuple(f"scaled_{name}" for name in FEATURE_NAMES)
HISTORY_TICKS = 8
TICKERS = ("INTC","GILD","GOOG","BABA","BA","DIS","T","WMT","FDX","MU")


@dataclass(frozen=True)
class TickRow:
    split: str
    ticker: str
    tick_utc: datetime
    active: bool
    features: tuple[float, ...]
    history: tuple[float, ...]
    target: int


def _parse(value: str) -> datetime:
    return datetime.fromisoformat(value).astimezone(timezone.utc)


def _load_labels() -> dict[str, object]:
    return json.loads(REFERENCE_LABELS_PATH.read_text(encoding="utf-8"))


def _stories_by_unit(labels: dict[str, object]) -> dict[tuple[str, str], list[dict[str, object]]]:
    return {
        (str(unit["split"]), str(unit["ticker"])): list(unit["stories"])
        for unit in labels["units"]
    }


def _training_target(
    tick: datetime,
    stories: Sequence[dict[str, object]],
) -> int:
    for story in stories:
        start = _parse(str(story["earliest_investigable_tick_utc"]))
        end = _parse(str(story["last_support_tick_utc"])) + timedelta(minutes=60)
        if start <= tick <= end:
            return 1
    return 0


def load_split_rows(split: str) -> list[TickRow]:
    labels = _load_labels()
    stories_by_unit = _stories_by_unit(labels)
    rows: list[TickRow] = []
    for ticker in TICKERS:
        path = FEATURE_ROOT / split / f"{ticker}.csv"
        raw_rows: list[tuple[datetime, bool, tuple[float, ...]]] = []
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                tick = _parse(str(row["tick_utc"]))
                raw_log60 = float(row["log_mentions_60m"])
                scaled = tuple(float(row[name]) for name in SCALED_FEATURE_NAMES)
                raw_rows.append((tick, raw_log60 > 0.0, scaled))

        history_vectors: list[tuple[float, ...]] = []
        for index, (_, _, scaled) in enumerate(raw_rows):
            start = max(0, index - HISTORY_TICKS + 1)
            hist = [item[2] for item in raw_rows[start:index + 1]]
            pad = [(0.0,) * len(FEATURE_NAMES)] * (HISTORY_TICKS - len(hist))
            flattened = tuple(value for vector in (*pad, *hist) for value in vector)
            history_vectors.append(flattened)

        stories = stories_by_unit.get((split, ticker), [])
        for (tick, active, scaled), history in zip(raw_rows, history_vectors):
            rows.append(
                TickRow(
                    split=split,
                    ticker=ticker,
                    tick_utc=tick,
                    active=active,
                    features=scaled,
                    history=history,
                    target=_training_target(tick, stories),
                )
            )
    return rows


def _story_windows(
    split: str,
) -> list[dict[str, object]]:
    labels = _load_labels()
    stories: list[dict[str, object]] = []
    for unit in labels["units"]:
        if unit["split"] != split:
            continue
        ticker = str(unit["ticker"])
        for story in unit["stories"]:
            story = dict(story)
            story["ticker"] = ticker
            story["match_start"] = (
                _parse(str(story["earliest_investigable_tick_utc"]))
                - timedelta(minutes=30)
            )
            story["match_end"] = (
                _parse(str(story["last_support_tick_utc"]))
                + timedelta(minutes=60)
            )
            stories.append(story)
    return stories


def evaluate_routes(
    split: str,
    rows: Sequence[TickRow],
    route_mask: Sequence[bool],
) -> dict[str, object]:
    if len(rows) != len(route_mask):
        raise ValueError("route mask length mismatch")
    stories = _story_windows(split)
    route_rows = [row for row, route in zip(rows, route_mask) if route]
    active_count = sum(row.active for row in rows)
    recalled = 0
    write_total = 0
    write_recalled = 0
    offsets: list[float] = []
    matched_route_keys: set[tuple[str, datetime]] = set()

    for story in stories:
        if story["label"] == "WRITE":
            write_total += 1
        candidates = [
            row
            for row in route_rows
            if row.ticker == story["ticker"]
            and story["match_start"] <= row.tick_utc <= story["match_end"]
        ]
        if not candidates:
            continue
        recalled += 1
        if story["label"] == "WRITE":
            write_recalled += 1
        first = min(candidates, key=lambda row: row.tick_utc)
        earliest = _parse(str(story["earliest_investigable_tick_utc"]))
        offsets.append((first.tick_utc - earliest).total_seconds() / 60.0)
        matched_route_keys.add((first.ticker, first.tick_utc))

    negative_routes = sum(
        1
        for row in route_rows
        if not any(
            story["ticker"] == row.ticker
            and story["match_start"] <= row.tick_utc <= story["match_end"]
            for story in stories
        )
    )
    return {
        "story_count": len(stories),
        "story_recall": recalled / len(stories) if stories else 0.0,
        "write_story_count": write_total,
        "write_story_recall": write_recalled / write_total if write_total else 0.0,
        "route_count": len(route_rows),
        "route_fraction_all_ticks": len(route_rows) / len(rows) if rows else 0.0,
        "active_tick_count": active_count,
        "active_route_fraction": len(route_rows) / active_count if active_count else 0.0,
        "negative_routes": negative_routes,
        "negative_routes_per_100_active_ticks": (
            negative_routes * 100.0 / active_count if active_count else 0.0
        ),
        "median_first_route_offset_minutes": (
            statistics.median(offsets) if offsets else None
        ),
    }


def _cusum_routes(
    rows: Sequence[TickRow],
    *,
    decay: float,
    drift: float,
    activity_weight: float,
    growth_weight: float,
    source_weight: float,
    threshold: float,
) -> list[bool]:
    routes: list[bool] = []
    states = {ticker: 0.0 for ticker in TICKERS}
    for row in rows:
        f = row.features
        activity = max(0.0, f[0]) + 0.5 * max(0.0, f[1])
        growth = max(0.0, f[2]) + 0.5 * max(0.0, f[3])
        sources = max(0.0, f[4]) + max(0.0, f[5])
        instant = (
            activity_weight * activity
            + growth_weight * growth
            + source_weight * sources
        )
        state = max(0.0, decay * states[row.ticker] + instant - drift)
        states[row.ticker] = state
        routes.append(bool(row.active and state >= threshold))
    return routes


def tune_cusum(tuning_rows: Sequence[TickRow]) -> dict[str, object]:
    best: dict[str, object] | None = None
    start = time.perf_counter()
    for decay, drift, aw, gw, sw, threshold in itertools.product(
        (0.0, 0.5, 0.8),
        (0.0, 0.5, 1.0),
        (0.5, 1.0),
        (0.5, 1.0, 1.5),
        (0.5, 1.0, 1.5),
        (1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0),
    ):
        routes = _cusum_routes(
            tuning_rows,
            decay=decay,
            drift=drift,
            activity_weight=aw,
            growth_weight=gw,
            source_weight=sw,
            threshold=threshold,
        )
        metrics = evaluate_routes("tuning", tuning_rows, routes)
        candidate = {
            "kind": "CODE_CUSUM",
            "params": {
                "decay": decay,
                "drift": drift,
                "activity_weight": aw,
                "growth_weight": gw,
                "source_weight": sw,
                "threshold": threshold,
            },
            "tuning_metrics": metrics,
        }
        key = (
            float(metrics["story_recall"]),
            -float(metrics["route_fraction_all_ticks"]),
            float(metrics["write_story_recall"]),
        )
        if best is None or key > best["_key"]:
            candidate["_key"] = key
            best = candidate
    assert best is not None
    best.pop("_key", None)
    best["grid_search_seconds"] = time.perf_counter() - start
    return best


def _hgb_training_arrays(rows: Sequence[TickRow]):
    X = [list(row.history) for row in rows]
    y = [row.target for row in rows]
    return X, y


def tune_hgb(
    development_rows: Sequence[TickRow],
    tuning_rows: Sequence[TickRow],
) -> dict[str, object]:
    X_dev, y_dev = _hgb_training_arrays(development_rows)
    X_tune = [list(row.history) for row in tuning_rows]
    start = time.perf_counter()
    best: dict[str, object] | None = None
    grids = itertools.product(
        (100, 200),
        (0.03, 0.10),
        (7, 15),
        (0.0, 1.0),
    )
    thresholds = tuple(round(x / 20.0, 2) for x in range(1, 20))
    for max_iter, learning_rate, max_leaf_nodes, l2 in grids:
        model = HistGradientBoostingClassifier(
            max_iter=max_iter,
            learning_rate=learning_rate,
            max_leaf_nodes=max_leaf_nodes,
            l2_regularization=l2,
            class_weight="balanced",
            random_state=20261002,
        )
        model.fit(X_dev, y_dev)
        probabilities = model.predict_proba(X_tune)[:, 1]
        for threshold in thresholds:
            routes = [
                bool(row.active and probability >= threshold)
                for row, probability in zip(tuning_rows, probabilities)
            ]
            metrics = evaluate_routes("tuning", tuning_rows, routes)
            candidate = {
                "kind": "CODE_HGB",
                "params": {
                    "max_iter": max_iter,
                    "learning_rate": learning_rate,
                    "max_leaf_nodes": max_leaf_nodes,
                    "l2_regularization": l2,
                    "class_weight": "balanced",
                    "threshold": threshold,
                },
                "tuning_metrics": metrics,
            }
            key = (
                float(metrics["story_recall"]),
                -float(metrics["route_fraction_all_ticks"]),
                float(metrics["write_story_recall"]),
            )
            if best is None or key > best["_key"]:
                candidate["_key"] = key
                best = candidate
    assert best is not None
    best.pop("_key", None)
    best["grid_search_seconds"] = time.perf_counter() - start
    return best


def _measure_cusum_latency(rows: Sequence[TickRow], params: dict[str, object]) -> dict[str, float]:
    samples: list[float] = []
    for _ in range(50):
        start = time.perf_counter_ns()
        _cusum_routes(rows, **{k: float(v) for k, v in params.items()})
        elapsed = time.perf_counter_ns() - start
        samples.append(elapsed / len(rows) / 1_000_000.0)
    samples.sort()
    return {
        "mean_ms_per_tick": statistics.mean(samples),
        "p95_ms_per_tick": samples[int(0.95 * (len(samples) - 1))],
    }


def run_code_baselines() -> dict[str, object]:
    development_rows = load_split_rows("development")
    tuning_rows = load_split_rows("tuning")
    if len(development_rows) != 320 or len(tuning_rows) != 320:
        raise ValueError("expected 320 rows per historical core split")

    cusum = tune_cusum(tuning_rows)
    hgb = tune_hgb(development_rows, tuning_rows)
    cusum["latency"] = _measure_cusum_latency(tuning_rows, cusum["params"])

    # Strong baseline selection is tuning-only. Holdout is intentionally not loaded.
    candidates = [cusum, hgb]
    strong = max(
        candidates,
        key=lambda item: (
            float(item["tuning_metrics"]["story_recall"]),
            -float(item["tuning_metrics"]["route_fraction_all_ticks"]),
            -float(item.get("latency", {}).get("p95_ms_per_tick", math.inf)),
        ),
    )
    payload = {
        "schema_version": 1,
        "kind": "historical_core_v3_1_code_baseline_freeze",
        "development_rows": len(development_rows),
        "tuning_rows": len(tuning_rows),
        "holdout_rows_loaded": 0,
        "feature_names": list(FEATURE_NAMES),
        "history_ticks": HISTORY_TICKS,
        "tick_training_target": (
            "positive from earliest_investigable_tick through last_support+60m; "
            "no pre-event future-derived positive labels"
        ),
        "candidates": candidates,
        "CODE_STRONG": {
            "kind": strong["kind"],
            "params": strong["params"],
            "tuning_metrics": strong["tuning_metrics"],
        },
        "evidence_boundary": {
            "holdout_loaded": False,
            "holdout_performance_inspected": False,
            "fly_results_used": False,
        },
    }
    write_json_atomic(RESULT_PATH, payload)
    return payload


if __name__ == "__main__":
    print(json.dumps(run_code_baselines(), indent=2, sort_keys=True))
