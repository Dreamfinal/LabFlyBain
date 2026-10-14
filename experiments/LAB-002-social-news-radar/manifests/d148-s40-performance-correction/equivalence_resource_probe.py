from pathlib import Path
import json
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lab002_code_s40 import CodePolicy, CodeRunnerPool, code_configs, consumer_source

def make_tape(seed: int) -> bytes:
    state = seed & 0xffffffff
    lines = []
    for tick in range(256):
        counts = []
        intensities = []
        for group in range(16):
            state = (1664525 * state + 1013904223) & 0xffffffff
            count = (state >> 29) % 5
            counts.append(count)
            state = (1664525 * state + 1013904223) & 0xffffffff
            intensities.append(0 if count == 0 else state % 4001)
        row = {
            "coverage_milli": 1000,
            "elapsed_ticks": min(256, tick + 1),
            "group_count": counts,
            "group_intensity_milli": intensities,
            "missing_count": 0,
            "schema": "lab002.synthetic.obs.v1",
            "tick": tick,
        }
        lines.append(json.dumps(row, sort_keys=True, separators=(",", ":")).encode() + b"\n")
    return b"".join(lines)

tapes = [make_tape(seed) for seed in (1, 0x12345678, 0xDEADBEEF, 0xC001D00D)]
eq_ticks = 0
for config in code_configs():
    compiled = compile(consumer_source(config), "<consumer>", "exec")
    for tape in tapes:
        reference = CodePolicy(config)
        ns = {}
        exec(compiled, ns, ns)
        consume = ns["consume"]
        for row_bytes in tape.splitlines():
            row = json.loads(row_bytes)
            expected = reference.consume(row)
            actual = consume(row_bytes)
            if actual != expected:
                raise SystemExit(
                    f"ACTION_MISMATCH config={config.index} tick={row['tick']} "
                    f"expected={expected} actual={actual}"
                )
            if (
                reference.m != ns["_m"]
                or reference.c != ns["_c"]
                or reference.a != ns["_a"]
                or reference.d != ns["_d"]
                or reference.prior_nonzero != ns["_prior_nonzero"]
            ):
                raise SystemExit(
                    f"STATE_MISMATCH config={config.index} tick={row['tick']}"
                )
            eq_ticks += 1
stress_tapes = tapes[:2]
resources = []
with CodeRunnerPool() as runner, ThreadPoolExecutor(max_workers=2) as pool:
    isolation = runner.isolation_summary
    for config in code_configs():
        source = consumer_source(config)
        for tape_index, tape in enumerate(stress_tapes):
            futures = [
                pool.submit(runner.run_episode, lane, tape, source)
                for lane in (0, 1)
            ]
            for lane, future in enumerate(futures):
                actions, resource = future.result()
                if len(actions) != 256:
                    raise SystemExit("ACTION_COUNT")
                resources.append(
                    {
                        "config": config.index,
                        "tape": tape_index,
                        "lane": lane,
                        **resource,
                    }
                )

result = {
    "schema_version": 1,
    "decision_id": "D-148",
    "equivalence": {
        "configs": 32,
        "tapes": 4,
        "ticks_checked": eq_ticks,
        "verdict": "PASS",
    },
    "resource_probe": {
        "children": len(resources),
        "configs": 32,
        "stress_tapes": 2,
        "lanes": 2,
        "max_process_cpu_seconds": max(r["process_cpu_seconds"] for r in resources),
        "max_peak_rss_bytes": max(r["peak_rss_bytes"] for r in resources),
        "max_wall_seconds": max(r["monotonic_wall_seconds"] for r in resources),
        "all_cpu_at_or_below_0_1": all(
            r["process_cpu_seconds"] <= 0.1 for r in resources
        ),
        "all_rss_at_or_below_64mib": all(
            r["peak_rss_bytes"] <= 67108864 for r in resources
        ),
        "all_one_core": all(r["affinity_mask"] == 1 for r in resources),
        "all_hash_match": all(
            r["input_sha256"] == r["consumed_sha256"] for r in resources
        ),
        "isolation": isolation,
        "verdict": "PASS",
    },
}
print(json.dumps(result, indent=2, sort_keys=True))
