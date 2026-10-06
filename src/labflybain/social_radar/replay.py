"""Replay verified development capture and export external blind audit packets."""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
from .clustering import Clusterer, ClusterConfig
from .collector import (
    CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US,
    CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS,
    _safe_output_path,
)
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


VALID_CLOCK_DOMAINS = {CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS, CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US}


def _validate_manifest_contract(manifest: dict, clock_domain: str, *, label: str, allow_legacy_source_local_clock: bool = False) -> bool:
    source = manifest.get("source")
    cursor_field = source.get("cursor_field") if isinstance(source, dict) else None
    if clock_domain == CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS and cursor_field != "cursor":
        if allow_legacy_source_local_clock:
            return True
        raise ValueError(f"{label} canonical replay requires manifest source.cursor_field='cursor' (or explicit legacy local-clock diagnostic)")
    if clock_domain == CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US and cursor_field not in {None, "time_us", "cursor"}:
        raise ValueError(f"{label} legacy replay has unsupported manifest source.cursor_field")
    return False


def _decision_clock(envelope: dict, event: dict, clock_domain: str) -> int:
    if clock_domain == CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS:
        value = envelope.get("received_monotonic_ns")
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("repaired replay requires integer received_monotonic_ns on every envelope")
        return value
    value = event.get("time_us")
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("legacy provider-time replay requires integer event time_us")
    return value


def replay(capture: Path, output: Path, shadow: Path | None = None, *, clock_domain: str | None = None, allow_legacy_source_local_clock: bool = False):
    if clock_domain not in VALID_CLOCK_DOMAINS:
        raise ValueError("replay requires explicit clock_domain: received_monotonic_ns or legacy_provider_time_us")
    output = _safe_output_path(output)
    if not output.is_absolute() or output.exists():
        raise ValueError("output must be a new external absolute directory")
    manifest = json.loads((capture / "manifest.json").read_text(encoding="utf-8"))
    if not manifest["complete"]:
        raise ValueError("refusing incomplete capture for final S10 report")
    manifest_domain = manifest.get("decision_clock", {}).get("domain")
    if manifest_domain is not None and manifest_domain != clock_domain:
        raise ValueError(f"replay clock domain {clock_domain!r} does not match capture manifest {manifest_domain!r}")
    legacy_source_local_clock = _validate_manifest_contract(
        manifest, clock_domain, label="primary",
        allow_legacy_source_local_clock=allow_legacy_source_local_clock,
    )
    output.mkdir(parents=True)
    started = time.perf_counter()
    fold, clusterer = Fold(clock_domain=clock_domain), Clusterer(ClusterConfig())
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
            decision_clock = _decision_clock(envelope, event, clock_domain)
            times.append(decision_clock)
            event_for_cluster = dict(event)
            event_for_cluster["received_monotonic_ns"] = envelope["received_monotonic_ns"]
            event_for_cluster["decision_clock"] = decision_clock
            event_for_cluster["decision_clock_domain"] = clock_domain
            row = clusterer.apply(event_for_cluster)
            if row is None:
                continue
            row["observed_ns"] = envelope["received_monotonic_ns"]
            row["decision_clock"] = decision_clock
            row["decision_clock_domain"] = clock_domain
            rows.append(row)
            serialized = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            log.write(serialized + "\n")
            assignment_hash.update((serialized + "\n").encode("utf-8"))
            if row["kind"] == "create":
                record = commit.get("record", {})
                document = {"id": str(row["event_index"]), "event_index": row["event_index"],
                    "time_us": row["time_us"], "observed_ns": envelope["received_monotonic_ns"],
                    "decision_clock": decision_clock, "decision_clock_domain": clock_domain,
                    "cluster_id": row["cluster_id"],
                    "account": row["account"], "uri": row["uri"], "cid": row["cid"],
                    "text": record.get("text", ""), "text_hash": row["normalized_text_hash"],
                    "urls": list(row["urls"]), "tokens": list(row["tokens"])}
                if row.get("quote_context") is not None:
                    document["quote_context"] = row["quote_context"]
                documents.append(document)
    replay_seconds = time.perf_counter() - started
    if not times:
        raise ValueError("no accepted commit timestamps")
    aggregate, sizing, followed = describe(rows, documents, manifest["started_monotonic_ns"],
        manifest["acquisition_finished_monotonic_ns"])
    # D097 blind launch is pair-only; editorial candidates remain diagnostic
    # population counts in the hidden map and are not emitted for judging.
    packets, hidden = prepare_packets(documents, followed, editorial_limit=0)
    write_json(output / "blind-packets.json", packets)
    write_json(output / "hidden-audit-map.json", hidden)
    write_json(output / "documents.json", documents)
    comparator = None
    if shadow is not None:
        shadow_manifest = json.loads((shadow / "manifest.json").read_text(encoding="utf-8"))
        if not shadow_manifest["complete"]:
            raise ValueError("shadow capture is incomplete")
        shadow_domain = shadow_manifest.get("decision_clock", {}).get("domain")
        if shadow_domain is not None and shadow_domain != clock_domain:
            raise ValueError("primary and shadow captures must use the same explicit replay clock domain")
        shadow_legacy_source_local_clock = _validate_manifest_contract(
            shadow_manifest, clock_domain, label="shadow",
            allow_legacy_source_local_clock=allow_legacy_source_local_clock,
        )
        if shadow_legacy_source_local_clock != legacy_source_local_clock:
            raise ValueError("primary and shadow legacy local-clock diagnostics must match")
        primary_host = manifest.get("source", {}).get("host")
        shadow_host = shadow_manifest.get("source", {}).get("host")
        if primary_host and shadow_host and primary_host != shadow_host:
            raise ValueError("primary and shadow captures must bind to the same Jetstream host")
        comparator_domain = (
            "legacy_provider_time_us"
            if legacy_source_local_clock or clock_domain == CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US
            else "provider_cursor"
        )
        comparator = compare_streams((e["event"] for e in iter_envelopes(capture)),
                                     (e["event"] for e in iter_envelopes(shadow)),
                                     clock_domain=comparator_domain)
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
              "clock_domain": clock_domain,
              "capture": {"primary": manifest,
                          "legacy_source_local_clock_diagnostic": legacy_source_local_clock,
                          "health": summarize_envelopes(iter_envelopes(capture), clock_domain=clock_domain),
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
    p.add_argument("--clock-domain", choices=tuple(sorted(VALID_CLOCK_DOMAINS)), required=True)
    p.add_argument("--allow-legacy-source-local-clock", action="store_true",
                   help="diagnostic-only: replay legacy captures without canonical cursor manifest using captured local receive clocks")
    args = p.parse_args()
    report = replay(args.capture.resolve(), args.output, args.shadow.resolve() if args.shadow else None,
                    clock_domain=args.clock_domain,
                    allow_legacy_source_local_clock=args.allow_legacy_source_local_clock)
    print(json.dumps({"output": str(args.output), "clustering": report["clustering"],
                      "audit": report["audit"], "sizing": report["sizing"]}, sort_keys=True))


if __name__ == "__main__":
    main()
