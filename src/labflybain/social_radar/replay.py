"""Replay verified development capture and export external blind audit packets."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
from .clustering import Clusterer, ClusterConfig
from .collector import _safe_output_path
from .continuity import compare_streams
from .development import describe, prepare_packets
from .fold import Fold, iter_envelopes
from .health import summarize_envelopes


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def pin(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024*1024), b""):
            h.update(part)
    return {"path": str(path.resolve()), "bytes": path.stat().st_size, "sha256": h.hexdigest()}


def replay(capture: Path, output: Path, shadow: Path | None = None):
    output = _safe_output_path(output)
    if not output.is_absolute() or output.exists():
        raise ValueError("output must be a new external absolute directory")
    manifest = json.loads((capture / "manifest.json").read_text(encoding="utf-8"))
    if not manifest["complete"]:
        raise ValueError("refusing incomplete capture for final S10 report")
    output.mkdir(parents=True)
    started = time.perf_counter()
    fold, clusterer = Fold(), Clusterer(ClusterConfig())
    statuses, event_kinds, commit_operations = Counter(), Counter(), Counter()
    documents, times, rows = [], [], []
    assignment_hash = hashlib.sha256()
    with (output / "assignments.ndjson").open("w", encoding="utf-8", newline="\n") as log:
        for envelope in iter_envelopes(capture):
            event = envelope["event"]
            event_kinds[event.get("kind", "missing")] += 1
            commit = event.get("commit", {})
            if event.get("kind") != "commit" or commit.get("collection") not in {
                    "app.bsky.feed.post", "app.bsky.feed.repost"}:
                continue
            commit_operations[commit.get("collection", "") + ":" + commit.get("operation", "")] += 1
            status = fold.apply(envelope)
            statuses[status["status"]] += 1
            if status["status"] not in {"applied", "tombstone"}:
                continue
            times.append(event["time_us"])
            row = clusterer.apply(event)
            if row is None:
                continue
            row["observed_ns"] = envelope["received_monotonic_ns"]
            rows.append(row)
            serialized = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            log.write(serialized + "\n")
            assignment_hash.update((serialized + "\n").encode("utf-8"))
            if row["kind"] == "create":
                record = commit.get("record", {})
                documents.append({"id": str(row["event_index"]), "event_index": row["event_index"],
                    "time_us": row["time_us"], "observed_ns": envelope["received_monotonic_ns"],
                    "cluster_id": row["cluster_id"],
                    "account": row["account"], "uri": row["uri"], "cid": row["cid"],
                    "text": record.get("text", ""), "text_hash": row["normalized_text_hash"],
                    "urls": list(row["urls"]), "tokens": list(row["tokens"])})
    replay_seconds = time.perf_counter() - started
    if not times:
        raise ValueError("no accepted commit timestamps")
    aggregate, sizing, followed = describe(rows, documents, manifest["started_monotonic_ns"],
        manifest["acquisition_finished_monotonic_ns"])
    packets, hidden = prepare_packets(documents, followed)
    write_json(output / "blind-packets.json", packets)
    write_json(output / "hidden-audit-map.json", hidden)
    write_json(output / "documents.json", documents)
    comparator = None
    if shadow is not None:
        shadow_manifest = json.loads((shadow / "manifest.json").read_text(encoding="utf-8"))
        if not shadow_manifest["complete"]:
            raise ValueError("shadow capture is incomplete")
        comparator = compare_streams((e["event"] for e in iter_envelopes(capture)),
                                     (e["event"] for e in iter_envelopes(shadow)))
    raw_bytes = sum(p["bytes"] for p in manifest["files"])
    wall = manifest["wall_seconds"]
    sizing["scenario_raw_bytes_6h"] = raw_bytes / wall * 21_600
    sizing["scenario_raw_bytes_24h"] = raw_bytes / wall * 86_400
    sizing["scenario_raw_bytes_54h"] = raw_bytes / wall * 194_400
    sizing["replay_seconds_observed"] = replay_seconds
    sizing["scenario_54h_replay_seconds_linear"] = replay_seconds / wall * 194_400
    aggregate.update({"fold_statuses": dict(statuses), "message_kinds": dict(event_kinds),
                      "commit_operations_including_overlap": dict(commit_operations),
                      "rejected_cluster_reasons": dict(Counter(r["reason"] for r in clusterer.audit_log() if not r["accepted"])),
                      "assignment_sequence_sha256": assignment_hash.hexdigest(),
                      "fold_active_record_count": len(fold.active),
                      "fold_tombstone_count": len(fold.tombstones)})
    report = {"schema_version": 1, "state_id": "S10", "protocol_frozen": False,
              "development_only": True,
              "capture": {"primary": manifest,
                          "health": summarize_envelopes(iter_envelopes(capture)),
                          "observed_comparator": comparator},
              "clustering": aggregate,
              "audit": {"pair_populations": hidden["pair_populations"],
                        "within_pair_sample": len(hidden["within_pairs"]),
                        "cross_pair_sample": len(hidden["cross_pairs"]),
                        "editorial_sample": len(packets["editorial_packets"]),
                        "editorial_population_counts": hidden["editorial_population_counts"],
                        "judgments": "PENDING_BLIND_INDEPENDENT_PASSES",
                        "reference_story_fragmentation_global": None},
              "sizing": sizing}
    write_json(output / "aggregate.json", report)
    write_json(output / "external-pins.json", [pin(p) for p in sorted(output.iterdir()) if p.is_file()])
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--capture", type=Path, required=True)
    p.add_argument("--shadow", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    report = replay(args.capture.resolve(), args.output, args.shadow.resolve() if args.shadow else None)
    print(json.dumps({"output": str(args.output), "clustering": report["clustering"],
                      "audit": report["audit"], "sizing": report["sizing"]}, sort_keys=True))


if __name__ == "__main__":
    main()
