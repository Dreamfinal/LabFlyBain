"""Causal raw-news replay for Code/Fly V4 development; no matrix and no LLM."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import importlib.util
from collections import Counter
import json
import sys
import time
from pathlib import Path

import psutil


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
SPEC = importlib.util.spec_from_file_location("preserved_angle_arena_v2", BASE / "angle_arena_v2.py")
arena = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(arena)


def replay(player: str, name: str, rounds: int = 40) -> dict:
    if player not in {"code", "fly"}:
        raise ValueError("invalid_player")
    if not name or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in name):
        raise ValueError("invalid_trial_name")

    dest = arena.WORKSPACE / "artifacts/code-fly-expansion-v4" / name
    if dest.exists():
        raise ValueError("trial_exists_choose_fresh_name")
    chunks = arena.load_feed()
    if not 1 <= rounds <= len(chunks):
        raise ValueError("invalid_round_count")

    module_name = f"{player}_angles_v4.py"
    module_path = ROOT / "src/labflybain" / module_name
    sources = [
        module_path,
        ROOT / "src/labflybain/angle_graph_v4.py",
        ROOT / "src/labflybain/atomic_facts_v4.py",
        ROOT / "src/labflybain/fly_angles_v2.py",
        BASE / "angle_arena_v2.py",
        BASE / "angle_output_schema_v2.json",
        BASE / "ANGLE_CONTRACT_V2.md",
        BASE / "ROUND2_QUALITY_RULES_V2.md",
        Path(__file__),
    ]
    if player == "fly":
        sources.append(BASE / "manifests/flywire-v783-lplc2-gf.json")

    source_bytes = {str(path.relative_to(ROOT)): path.read_bytes() for path in sources}
    source_hashes = {name: hashlib.sha256(raw).hexdigest() for name, raw in source_bytes.items()}

    dest.mkdir(parents=True)
    for relative, raw in source_bytes.items():
        snapshot = dest / "source-snapshot" / relative
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        snapshot.write_bytes(raw)

    arena.save(dest / "manifest.json", {
        "player": player,
        "mode": "development_tuning_not_round3",
        "method": "raw_event_graph_v4_no_matrix",
        "rounds": rounds,
        "feed_sha256": arena.FEED_SHA,
        "source_hashes": source_hashes,
        "started_at_utc": arena.now(),
        "target_usable_nonduplicate_per_player": 687,
        "matrix_runtime_input": False,
        "matrix_v11_role": "training_and_regression_evidence_only",
        "luna_paused": True,
        "holdout_opened": False,
    })

    sys.path.insert(0, str(ROOT / "src"))
    import_start = time.perf_counter()
    if player == "code":
        from labflybain.code_angles_v4 import CodeAnglesV4
        engine = CodeAnglesV4()
    else:
        from labflybain.fly_angles_v4 import FlyAnglesV4
        engine = FlyAnglesV4()
    import_init_seconds = time.perf_counter() - import_start

    process = psutil.Process()
    seen: dict = {}
    dates: dict = {}
    latest: dict = {}
    previous_state = "{}"
    samples: list[dict] = []
    started = time.perf_counter()
    cpu_started = time.process_time()
    answer = None

    try:
        for number, chunk in enumerate(chunks[:rounds], 1):
            for relative, expected in source_hashes.items():
                if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                    raise ValueError("source_changed_during_trial")
            payload = dict(chunk, previous_private_state=previous_state)
            tick_start = time.perf_counter()
            answer = engine.process_tick(chunk)
            seen, dates = arena.validate(answer, payload, seen, dates)
            previous_state = answer["private_state"]
            for item in answer["discoveries"]:
                latest[item["discovery_id"]] = item
            arena.save(dest / "rounds" / f"{number:03}" / "commit.json", {
                "input": payload,
                "output": answer,
                "input_sha256": arena.digest(payload),
                "output_sha256": arena.digest(answer),
                "accepted_at_utc": arena.now(),
            })
            samples.append({
                "round": number,
                "emissions": len(answer["discoveries"]),
                "latest_unique_discoveries": len(latest),
                "wall_seconds": time.perf_counter() - tick_start,
                "rss_bytes": process.memory_info().rss,
                "engine_candidates": len(getattr(getattr(engine, "graph", None), "candidates", {})),
                "pending_candidates": getattr(getattr(engine, "graph", None), "diagnostics", lambda: {})().get("pending"),
                "omitted_candidate_versions": getattr(engine, "last_omitted_count", None),
                "diversity_budget_suppressed": getattr(engine, "last_budget_suppressed", 0),
            })
    except Exception as exc:
        arena.save(dest / "failure.json", {
            "completed_rounds": len(samples),
            "error": str(exc),
            "type": type(exc).__name__,
            "at_utc": arena.now(),
        })
        if isinstance(answer, dict):
            arena.save(dest / "rejected-output.json", answer)
        raise

    full_feed = rounds == len(chunks) == 40 and len(seen) == 686
    graph = getattr(engine, "graph", None)
    graph_diag = getattr(graph, "diagnostics", lambda: {})()
    generated = len(latest)
    reuse_counts = Counter(
        rid for item in latest.values() for rid in item["evidence_record_ids"]
    )
    pending_keys = {
        candidate.semantic_key for candidate in getattr(graph, "pending", lambda: [])()
    } if graph is not None else set()
    summary = {
        "player": player,
        "mode": "development_tuning_not_round3",
        "method": "raw_event_graph_v4_no_matrix",
        "matrix_runtime_input": False,
        "rounds": len(samples),
        "raw_records": len(seen),
        "candidate_angles_emitted_unique": generated,
        "engine_semantic_candidates": graph_diag.get("candidates"),
        "engine_events": graph_diag.get("events"),
        "engine_edges": graph_diag.get("edges"),
        "emissions": sum(sample["emissions"] for sample in samples),
        "wall_seconds": time.perf_counter() - started,
        "cpu_seconds": time.process_time() - cpu_started,
        "import_init_seconds": import_init_seconds,
        "peak_sampled_rss_bytes": max(sample["rss_bytes"] for sample in samples),
        "resource_scope": "causal replay + v2 validation + source checks + commit I/O; interpreter/harness startup excluded, engine import/init separate; RSS sampled after ticks",
        "inference_tokens": 0,
        "billed_usd": None,
        "editor_accepted_angles": None,
        "full_feed_completed": full_feed,
        "generation_target_687_met": bool(full_feed and generated >= 687),
        "target_reached": None,
        "target_status": (
            "partial_trial_not_target_evidence"
            if not full_feed
            else "requires_full_editorial_review"
            if generated >= 687
            else "fails_generation_count"
        ),
        "raw_record_ids_cited": len(reuse_counts),
        "max_raw_record_reuse": max(reuse_counts.values(), default=0),
        "raw_records_reused_12_plus": sum(count >= 12 for count in reuse_counts.values()),
        "raw_records_reused_24_plus": sum(count >= 24 for count in reuse_counts.values()),
        "diversity_budget_suppressed": sum(
            sample.get("diversity_budget_suppressed", 0) for sample in samples
        ),
        "pair_angles": sum(1 for item in latest.values() if len(item["evidence_groups"]) == 2),
        "multi_event_angles": sum(1 for item in latest.values() if len(item["evidence_groups"]) >= 3),
        "exact_writer_questions": len({item["writer_question"] for item in latest.values()}),
        "distinct_question_count_scope": "exact text only; semantic uniqueness is candidate-key based and still requires editorial review",
        "graph_diagnostics": graph_diag,
        "engine_diagnostics": getattr(engine, "diagnostics", {}),
        "feed_sha256": arena.FEED_SHA,
        "completed_at_utc": arena.now(),
    }

    if graph is not None:
        arena.save(dest / "atomic-fact-index.json", [
            asdict(fact) for fact in graph.atomic_index.facts.values()
        ])
        arena.save(dest / "atomic-cluster-index.json", graph.atomic_index.cluster_rows())
        arena.save(dest / "event-index.json", [{
            "record_id": event.record_id,
            "observed_at_utc": event.observed_at_utc,
            "source": event.source,
            "title": event.title,
            "order": event.order,
            "tick": event.tick,
            "actors": list(event.actors),
            "objects": [[name, specific] for name, specific in event.objects],
            "roles": sorted(event.roles),
            "topics": sorted(event.topics),
            "polarity": event.polarity,
            "direct_marker": event.direct_marker,
        } for event in graph.events])
        arena.save(dest / "candidate-index.json", [{
            "semantic_key": candidate.semantic_key,
            "discovery_id": candidate.discovery_id,
            "lens_family": candidate.lens_family,
            "event_record_ids": [event.record_id for event in candidate.events],
            "edge_score": candidate.edge_score,
            "role_labels": list(candidate.role_labels),
            "bridge_labels": list(candidate.bridge_labels),
            "affected_parties": list(candidate.affected_parties),
            "direct": candidate.direct,
            "relation_kind": candidate.relation_kind,
            "first_created_tick": candidate.first_created_tick,
            "quality_features": candidate.quality_features,
            "pending_at_end": candidate.semantic_key in pending_keys,
        } for candidate in graph.candidates.values()])
    arena.save(dest / "resource-samples.json", samples)
    arena.save(dest / "discovery-index.json", list(latest.values()))
    arena.save(dest / "summary.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--player", choices=("code", "fly"), required=True)
    parser.add_argument("--trial", required=True)
    parser.add_argument("--rounds", type=int, default=40)
    args = parser.parse_args()
    print(json.dumps(replay(args.player, args.trial, args.rounds), ensure_ascii=False))
