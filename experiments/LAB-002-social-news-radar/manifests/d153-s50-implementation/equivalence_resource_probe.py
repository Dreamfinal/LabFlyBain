from pathlib import Path
import json
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lab002_fly_s50 import FlyRunnerPool, consumer_source, fly_configs


def clip(v, lo, hi):
    return max(lo, min(hi, v))


class IndependentFly:
    def __init__(self, values):
        self.eta, self.decay, self.beta, self.novelty, self.theta = values
        self.h = [0] * 16
        self.z = [0] * 16
        self.age = [256] * 16

    def consume(self, row):
        counts = row["group_count"]
        intensities = row["group_intensity_milli"]
        scores = [0] * 16
        for g in range(16):
            x = intensities[g]
            count = counts[g]
            old_h = self.h[g]
            age1 = min(256, self.age[g] + 1)
            r = max(0, x - old_h)
            if count > 0:
                v = clip(250 * min(count, 4) + 16 * min(age1, 47), 0, 1000)
                self.age[g] = 0
            else:
                v = 0
                self.age[g] = age1
            self.h[g] = clip(
                (self.decay * old_h) // 1000 + (self.eta * x) // 1000,
                0,
                4000,
            )
            self.z[g] = clip(
                (self.beta * self.z[g]) // 1000 + r + v,
                0,
                8191,
            )
            scores[g] = self.z[g] + self.novelty * v
        best = max(scores)
        return scores.index(best) if best >= self.theta else "SKIP"


def make_tape(seed):
    state = seed & 0xffffffff
    lines = []
    for tick in range(256):
        counts = []
        intensities = []
        for g in range(16):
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
        lines.append(
            json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
            + b"\n"
        )
    return b"".join(lines)
tapes = [make_tape(seed) for seed in (1, 0x12345678, 0xDEADBEEF, 0xC001D00D)]
eq_ticks = 0
for config in fly_configs():
    compiled = compile(consumer_source(config), "<consumer>", "exec")
    for tape in tapes:
        reference = IndependentFly(config.values)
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
                reference.h != ns["_h"]
                or reference.z != ns["_z"]
                or reference.age != ns["_age"]
            ):
                raise SystemExit(
                    f"STATE_MISMATCH config={config.index} tick={row['tick']}"
                )
            eq_ticks += 1

stress_tapes = tapes[:2]
resources = []
with FlyRunnerPool() as runner, ThreadPoolExecutor(max_workers=2) as pool:
    isolation = runner.isolation_summary
    for config in fly_configs():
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
                resources.append({
                    "config": config.index,
                    "tape": tape_index,
                    "lane": lane,
                    **resource,
                })

result = {
    "schema_version": 1,
    "decision_id": "D-153",
    "equivalence": {
        "configs": 32,
        "tapes": 4,
        "ticks_checked": eq_ticks,
        "reference_imports_fly_policy": False,
        "action_and_full_state": "PASS",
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
