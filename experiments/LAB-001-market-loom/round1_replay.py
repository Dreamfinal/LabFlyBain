"""One-shot local Code/Fly development replay with raw artifacts and RSS samples."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPO = BASE.parents[1]


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def save(path, value):
    path.write_bytes(encoded(value))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def quantile(values, p):
    values = sorted(values)
    pos = (len(values) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def child(args):
    # Imports, feed reads, initialization, validation and output writes are charged.
    import jsonschema
    config = json.loads((BASE / "ROUND1_CONFIG.json").read_bytes())
    if args.contestant == "code":
        from labflybain.code_v4 import CodeV4, CodeV4Config
        contestant = CodeV4(CodeV4Config(**config["code"]))
    else:
        from labflybain.fly_v4 import FlyV4, FlyV4Config
        contestant = FlyV4(FlyV4Config(**config["fly"]))
    schema = json.loads((BASE / "luna_output_schema_v4.json").read_bytes())
    # The 6000 private-state cap belongs to Luna, not the local persistent processes.
    schema["properties"]["private_state"].pop("maxLength", None)
    validator = jsonschema.Draft202012Validator(schema)
    first_dates, allowed, index, records, samples = {}, set(), {}, 0, []
    cited_ids, ever_signal = set(), set()
    emissions_by_state = {"WATCH": 0, "SIGNAL": 0}
    cap_omissions, cap_ticks = 0, 0
    feed_digest = hashlib.sha256()
    ticks = 0
    with args.feed.open("rb") as stream:
        while True:
            started = time.perf_counter()
            raw = stream.readline()
            if not raw:
                break
            feed_digest.update(raw)
            chunk = json.loads(raw)
            ticks += 1
            records += len(chunk["records"])
            allowed.update(r["record_id"] for r in chunk["records"])
            out = contestant.process_tick(chunk)
            out = json.loads(encoded(out))  # Charge the actual serialized state/output round trip.
            validator.validate(out)
            if len(encoded(out["discoveries"])) > 32000:
                raise ValueError("discovery_byte_limit")
            if out["discoveries"] != sorted(out["discoveries"], key=lambda i: (-i["confidence"], i["discovery_id"])):
                raise ValueError("discovery_order")
            seen = set()
            for item in out["discoveries"]:
                ident = item["discovery_id"]
                if ident in seen:
                    raise ValueError("duplicate_discovery")
                seen.add(ident)
                if item["first_detected_at_utc"] != first_dates.get(ident, chunk["observed_at_utc"]):
                    raise ValueError("first_detection_time")
                if len(set(item["evidence_record_ids"])) != len(item["evidence_record_ids"]) or not set(item["evidence_record_ids"]) <= allowed:
                    raise ValueError("invalid_evidence")
                first_dates[ident] = item["first_detected_at_utc"]
                cited_ids.update(item["evidence_record_ids"])
                emissions_by_state[item["state"]] += 1
                if item["state"] == "SIGNAL":
                    ever_signal.add(ident)
                if ident not in index:
                    index[ident] = {"first_round": ticks, "first": item, "latest": item, "emissions": 0}
                index[ident]["latest"] = item
                index[ident]["emissions"] += 1
            if not chunk["final_chunk"] and out["discoveries"]:
                raise ValueError("nonfinal_emission")
            omitted = getattr(contestant, "last_omitted_count", 0)
            cap_omissions += omitted
            cap_ticks += int(omitted > 0)
            round_dir = args.output / "rounds" / f"{ticks:03d}"
            round_dir.mkdir(parents=True)
            (round_dir / "input.json").write_bytes(raw)
            save(round_dir / "output.json", out)
            elapsed = time.perf_counter() - started
            samples.append(elapsed)
            save(round_dir / "receipt.json", {"round": ticks, "observed_at_utc": chunk["observed_at_utc"],
                "input_sha256": hashlib.sha256(raw).hexdigest(), "output_sha256": sha(round_dir / "output.json"),
                "valid": True, "tick_compute_seconds": elapsed, "discovery_candidates": getattr(contestant, "last_candidate_count", None),
                "omitted_by_output_caps": getattr(contestant, "last_omitted_count", None)})
    if feed_digest.hexdigest() != config["feed_sha256"] or ticks != config["ticks"] or records != config["records"]:
        raise ValueError("feed_integrity")
    save(args.output / "discovery-index.json", index)
    counts = {state: sum(row["latest"]["state"] == state for row in index.values()) for state in ("WATCH", "SIGNAL")}
    result = {"status": "COMPLETE", "contestant": args.contestant, "ticks": ticks, "records": records,
              "feed_sha256": feed_digest.hexdigest(), "distinct_discovery_ids": len(index), "latest_states": counts,
              "emissions": sum(row["emissions"] for row in index.values()),
              "emissions_by_state": emissions_by_state, "distinct_cited_raw_ids": len(cited_ids),
              "ever_signal_ids": len(ever_signal), "ticks_with_cap_omissions": cap_ticks,
              "omitted_candidate_versions_by_caps": cap_omissions,
              "tick_latency_seconds": {"scope": "read/decode/process/state serialization/schema validation/input-output writes; receipt write excluded",
                  "p50": quantile(samples, .5), "p95": quantile(samples, .95), "sum": sum(samples)},
              "inference_tokens": {"input": 0, "cached_input": 0, "output": 0, "total": 0},
              "billed_usd": None, "formal_score": None, "tuning_performed": False,
              "configuration": config[args.contestant]}
    save(args.output / "child-summary.json", result)
    # process_time is cumulative since process creation, includes interpreter/imports.
    result["cpu_user_plus_kernel_seconds_at_final_report"] = time.process_time()
    print(json.dumps(result), flush=True)


def parent(args):
    import psutil
    config = json.loads((BASE / "ROUND1_CONFIG.json").read_bytes())
    if sha(args.feed) != config["feed_sha256"]:
        raise ValueError("feed_integrity")
    # Refuse reuse: preserve failed/complete original attempts rather than overwrite.
    args.output.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__), BASE / "ROUND1_CONFIG.json", REPO / "src/labflybain" / f"{args.contestant}_v4.py",
             BASE / "ALGORITHM_SPEC_V4.md", BASE / "luna_output_schema_v4.json", REPO / "src/labflybain/gdelt_probe.py"]
    if args.contestant == "fly":
        paths.append(BASE / "manifests/flywire-v783-lplc2-gf.json")
    freeze = {str(p.relative_to(REPO)): sha(p) for p in paths}
    save(args.output / "pre-run-manifest.json", {"kind": "owner_round1_untuned", "contestant": args.contestant,
        "recorded_at_utc": utc(), "config": config[args.contestant], "feed_sha256": sha(args.feed),
        "source_hashes": freeze, "python": sys.version, "fresh_process": True, "tuning": False})
    command = [sys.executable, str(Path(__file__)), "--child", "--contestant", args.contestant, "--feed", str(args.feed), "--output", str(args.output)]
    env = dict(os.environ, PYTHONPATH=str(REPO / "src"), PYTHONIOENCODING="utf-8")
    started_at = utc()
    started = time.perf_counter()
    with (args.output / "stdout.jsonl").open("wb") as stdout, (args.output / "stderr.txt").open("wb") as stderr:
        proc = subprocess.Popen(command, cwd=REPO, env=env, stdout=stdout, stderr=stderr)
        process = psutil.Process(proc.pid)
        rss_samples, cpu_samples, sampling_errors = [], [], []
        while proc.poll() is None:
            try:
                tree = [process] + process.children(recursive=True)
                rss = sum(p.memory_info().rss for p in tree)
                cpu = sum(p.cpu_times().user + p.cpu_times().system for p in tree)
                rss_samples.append({"seconds": time.perf_counter() - started, "rss_bytes": rss, "process_count": len(tree)})
                cpu_samples.append(cpu)
            except psutil.NoSuchProcess:
                break
            except (psutil.AccessDenied, OSError) as exc:
                sampling_errors.append(type(exc).__name__)
            time.sleep(.1)
        proc.wait()
    elapsed = time.perf_counter() - started
    save(args.output / "resource-samples.json", {"requested_interval_seconds": .1, "rss": rss_samples, "errors": sampling_errors})
    measured_span = rss_samples[-1]["seconds"] - rss_samples[0]["seconds"] if len(rss_samples) > 1 else 0.
    memory_integral = sum((b["seconds"] - a["seconds"]) * (a["rss_bytes"] + b["rss_bytes"]) / 2 / 2**30 for a, b in zip(rss_samples, rss_samples[1:]))
    result = {"status": "FAILED", "exit_code": proc.returncode}
    if proc.returncode == 0:
        lines = (args.output / "stdout.jsonl").read_bytes().splitlines()
        result = json.loads(lines[-1])
    resource = {"started_at_utc": started_at, "ended_at_utc": utc(), "wall_seconds_including_startup_and_poll_exit_detection": elapsed,
                "cpu_user_plus_kernel_seconds": result.get("cpu_user_plus_kernel_seconds_at_final_report"),
                "sampled_cpu_seconds_last_alive": cpu_samples[-1] if cpu_samples else None,
                "sampled_peak_tree_rss_bytes": max((s["rss_bytes"] for s in rss_samples), default=None),
                "sampled_tree_rss_gib_seconds": memory_integral if len(rss_samples) > 1 else None,
                "sample_count": len(rss_samples), "sampled_span_seconds": measured_span,
                "uncovered_wall_seconds": elapsed - measured_span, "sampling_errors": sampling_errors,
                "memory_integral_observation_valid": len(rss_samples) > 1 and not sampling_errors,
                "full_memory_cost_score_valid": False,
                "rss_limitations": "Sampled peak may miss transients. Integral covers adjacent observed samples only; startup/exit gaps not guessed. Wall includes up to100ms poll detection. CPU reported just before final stdout/exit; last write/teardown unmeasured."}
    result.update(resources=resource, source_hashes=freeze, output_path=str(args.output))
    save(args.output / "summary.json", result)
    print(json.dumps(result))
    return proc.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contestant", choices=("code", "fly"), required=True)
    parser.add_argument("--feed", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args()
    if args.child:
        child(args)
    else:
        raise SystemExit(parent(args))
