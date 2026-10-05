"""Independent, offline verifier for the shared A5 S60 dev harness.

The host owns identities, ordering, labels and isolation evidence.  This
verifier consumes only the host manifest, launch map, stage wire bytes and
worker outputs.  It never opens labels or a generator and it never launches a
controller.  Every score/state/request is replayed with the frozen D077/D079
implementations, then the new no-file quality rows are projected back to the
accepted legacy row shape for exact hash comparison.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import re
import sys
from typing import Any, Iterable


REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src"
sys.path.insert(0, str(SRC))
from labflybain.a5_v1.code import Adaptive24  # noqa: E402
from labflybain.a5_v1.fly import PN24  # noqa: E402
from labflybain.a5_v1.payload import decode  # noqa: E402


TICKS = 1024
STREAMS = 336
REPETITIONS = 5
CONTROLLERS = ("Code", "Fly")
MATERIAL = ("F02", "F03", "F04", "F06", "F07", "F10", "F11")
_HEX = re.compile(r"^-?0x[0-9a-f]+(?:\.[0-9a-f]*)?p[+-][0-9]+$", re.I)

# Accepted D077/D079 replay pins.  The score pin is the canonical legacy
# replay JSONL (not the quality gzip), state is the concatenated state/score
# digest, and quality is the decompressed canonical row stream digest.
LEGACY = {
    "Code": {
        "score": "7402aa842fc4872915499fcfce3f673a48bd2464a5c828a06ebe827c3ffd9c57",
        "state": "47bacea0c1587bd7dbfcc9f95259e03f507db31ca603b23c3f35d75035c1cb44",
        "quality": "561e6944b8aec623c796680e514e209ef2a8f8b4da859d332bf3d67ee46e7fcd",
    },
    "Fly": {
        "score": "02ead86e7d8e25240be317757a5d361ada027d1b4ee026ad8e6243eb4253be98",
        "state": "2f42c346d80cc97e0a4976a6e54dc35e4049c6610e9850fc691d5d7328a18e76",
        "quality": "bb9addfc5757f0771813b2705ad29c0477be3090a41baad9f0be4d39de73d178",
    },
}
FROZEN_SOURCE = {
    "src/labflybain/a5_v1/code.py": {"bytes": 2982, "sha256": "5603d84a6bcce40f5cde3dea93f3b2bd4a9f51ae51ba261cb0d6152a199b5f6d"},
    "src/labflybain/a5_v1/fly.py": {"bytes": 4691, "sha256": "1bedf2b76abbdf7e61bd01953764e81ca8cc763659f755088ddb3f6e2fc1415e"},
    "src/labflybain/a5_v1/payload.py": {"bytes": 3823, "sha256": "e72e95e80be65c0374f8d43bc19252ab26a82638c039b3ea57b5d4089a4c7bab"},
}


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")


def pin(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def _fail(message: str) -> None:
    raise AssertionError(message)


def _require(condition: bool, message: str) -> None:
    if not condition:
        _fail(message)


def _json(path: Path) -> Any:
    return json.loads(path.read_bytes())


def _rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def _finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _hex_equal(actual: Any, expected: float | None) -> bool:
    if expected is None:
        return actual is None
    return isinstance(actual, str) and _HEX.fullmatch(actual) and actual == expected.hex()


def _hex_state(controller: Any) -> dict[str, list[str]]:
    return controller.state_hex()


def _read_quality(stage: Path) -> tuple[list[dict[str, Any]], str]:
    path = stage / "out/quality.jsonl.gz"
    _require(path.is_file(), f"missing quality output: {path}")
    rows: list[dict[str, Any]] = []
    raw = hashlib.sha256()
    with gzip.open(path, "rb") as stream:
        for line in stream:
            _require(line.endswith(b"\n"), f"quality line lacks LF: {path}")
            raw.update(line)
            value = json.loads(line)
            _require(isinstance(value, dict), "quality row is not an object")
            rows.append(value)
        _require(stream.read() == b"", f"quality gzip has trailing data: {path}")
    _require(len(rows) == TICKS, f"expected {TICKS} quality rows: {path}")
    return rows, raw.hexdigest()


def _events(stage: Path, entry: dict[str, Any]) -> tuple[bytes, list[dict[str, Any]]]:
    data = (stage / "inputs/input.jsonl").read_bytes()
    expected_pin = entry["pin"]
    _require(pin(stage / "inputs/input.jsonl") == expected_pin,
             f"input pin mismatch for {entry['legacy_file']}")
    lines = data.splitlines(keepends=True)
    _require(len(lines) == TICKS, "input must contain exactly 1024 lines")
    _require([hashlib.sha256(line).hexdigest() for line in lines] == entry["tick_sha256"],
             f"input tick hash mismatch for {entry['legacy_file']}")
    events = []
    for k, line in enumerate(lines):
        event = decode(line)
        _require(event["k"] == k, f"nonconsecutive event clock at {k}")
        events.append(event)
    return data, events


def _verify_warmup(stage: Path, warmup: dict[str, Any], expected_bytes: bytes) -> None:
    path = stage / "inputs/warmup.jsonl"
    _require(path.is_file(), f"missing warmup: {path}")
    data = path.read_bytes()
    _require(data == expected_bytes, "warmup bytes differ from canonical D074 F01/run0 stream")
    _require(pin(path) == warmup["pin"], "warmup pin mismatch")
    lines = data.splitlines(keepends=True)
    _require(len(lines) == TICKS, "warmup must contain exactly 1024 lines")
    for k, line in enumerate(lines):
        _require(decode(line)["k"] == k, "warmup clock is not consecutive")


def _legacy_row(row: dict[str, Any], controller: str, filename: str) -> dict[str, Any]:
    """Map a new shared row to the exact D077/D079 quality schema."""
    _require("file" not in row, "controller output leaked host file identity")
    _require("k" in row and "kind" in row and "guard" in row,
             "quality row missing common fields")
    score = row.get("score")
    if score is None and "r" in row:
        score = row["r"]
    out: dict[str, Any] = {
        "file": filename,
        "k": row["k"],
        "kind": row["kind"],
        "guard": row["guard"],
        "score": score,
    }
    if controller == "Fly":
        for key in ("w_before", "w_after", "x"):
            _require(key in row, f"Fly quality row missing {key}")
            out[key] = row[key]
    else:
        before_key = "code_before" if "code_before" in row else "before"
        after_key = "code_after" if "code_after" in row else "after"
        _require(before_key in row and after_key in row,
                 "Code quality row missing code state diagnostics")
        out["before"] = row[before_key]
        out["after"] = row[after_key]
    out["request"] = row.get("request")
    out["grant"] = row.get("grant")
    out["delivery"] = row.get("delivery")
    return out


def _controller(name: str) -> tuple[Any, float]:
    if name == "Code":
        return Adaptive24((0.05, 0.10, 0.05, 0.90, 0.50)), float.fromhex("0x1.64b1e5e797e9ap+1")
    if name == "Fly":
        return PN24(), float.fromhex("0x1.b27a5bdadee8fp-3")
    _fail(f"unknown controller {name}")
    raise AssertionError


def _frozen_order(family: str, run: int, repetition: int) -> tuple[str, str]:
    """Section 8 locked-namespace recipe, used only as an ordering oracle."""
    _require(family in tuple(f"F{i:02}" for i in range(1, 14)) and 0 <= run < 64,
             "invalid frozen ordering identity")
    _require(type(repetition) is int and 0 <= repetition < REPETITIONS,
             "invalid frozen ordering repetition")
    message = f"A5-PCV1/locked/{family}/{run}/order/0".encode()
    first = int.from_bytes(hashlib.sha256(message).digest()[:8], "big") % 2
    pair = ("Fly", "Code") if first == 0 else ("Code", "Fly")
    return pair if repetition % 2 == 0 else pair[::-1]


def _verify_rows(stage: Path, entry: dict[str, Any], controller_name: str,
                 rows: list[dict[str, Any]], events: list[dict[str, Any]] | None = None
                 ) -> tuple[bytes, str, str, str, list[dict[str, Any]]]:
    if events is None:
        _, events = _events(stage, entry)
    controller, theta = _controller(controller_name)
    quality_digest = hashlib.sha256()
    no_file_digest = hashlib.sha256()
    score_records: list[dict[str, Any]] = []
    score_hash = hashlib.sha256()
    state_run = hashlib.sha256()
    legacy_rows: list[dict[str, Any]] = []
    scores: list[str | None] = []
    kinds: list[str] = []
    used = 0
    for k, (event, row) in enumerate(zip(events, rows)):
        _require(row.get("k") == k and row.get("kind") == event["kind"],
                 f"quality identity mismatch at tick {k}")
        before_state = _hex_state(controller)
        score, request = controller.step(event, theta)
        if k % 64 == 0:
            used = 0
        grant = bool(request) and used < 4
        if grant:
            used += 1
        _require(row.get("request") is request, f"request mismatch at tick {k}")
        _require(row.get("grant") is grant and row.get("delivery") is grant,
                 f"scheduler mismatch at tick {k}")
        denial_key = "denied" if "denied" in row else "denial" if "denial" in row else None
        if denial_key is not None:
            _require(row[denial_key] is (bool(request) and not grant),
                     f"denial mismatch at tick {k}")
        _require(row.get("guard") is bool(controller.tainted), f"guard mismatch at tick {k}")
        if score is None:
            _require(row.get("score") is None and row.get("r") is None,
                     f"guarded score was updated at tick {k}")
        else:
            _require(_hex_equal(row.get("score"), score), f"score mismatch at tick {k}")
            if controller_name == "Fly" and "r" in row:
                _require(_hex_equal(row["r"], score), f"Fly r mismatch at tick {k}")
        expected = _hex_state(controller)
        if controller_name == "Fly":
            _require(row.get("w_after") == expected, f"Fly state-after mismatch at tick {k}")
            if score is None:
                expected_x = None
            else:
                expected_x = [max(event["q"][i] / 1_000_000.0 - float.fromhex(before_state["w"][i]), 0.0).hex()
                              for i in range(24)]
            _require(row.get("w_before") == before_state, f"Fly state-before mismatch at tick {k}")
            _require(row.get("x") == expected_x, f"Fly response-vector mismatch at tick {k}")
        else:
            after_key = "code_after" if "code_after" in row else "after"
            before_key = "code_before" if "code_before" in row else "before"
            _require(row.get(after_key) == expected, f"Code state-after mismatch at tick {k}")
            _require(row.get(before_key) == before_state, f"Code state-before mismatch at tick {k}")
            diagnostics = row.get("code_diagnostics")
            if diagnostics is not None:
                _require(isinstance(diagnostics, dict), "Code diagnostics must be an object")
                _require(diagnostics.get("state_after") == expected, "Code diagnostic state mismatch")
        state_run.update(controller.state_bytes())
        state_run.update(b"A" if score is None else __import__("struct").pack("=d", score))
        scores.append(None if score is None else score.hex())
        kinds.append(event["kind"])
        legacy = _legacy_row(row, controller_name, entry["legacy_file"])
        legacy_rows.append(legacy)
        content = canonical(legacy)
        quality_digest.update(content)
        no_file = dict(legacy)
        no_file.pop("file")
        no_file_digest.update(canonical(no_file))
    run_state = state_run.hexdigest()
    record = {"file": entry["legacy_file"], "scores": scores, "kinds": kinds,
              "intrinsic_state_score_sha256": run_state}
    score_content = canonical(record)
    score_hash.update(score_content)
    score_records.append(record)
    trace_hash = hashlib.sha256(canonical({"scores": scores, "kinds": kinds})).hexdigest()
    return score_content, run_state, quality_digest.hexdigest(), no_file_digest.hexdigest(), legacy_rows


def _require_repetition_quality_identity(expected: str, actual: str) -> None:
    """A repeated stage must carry the exact decompressed quality byte stream."""
    _require(actual == expected, "repetition quality bytes differ from independently replayed repetition zero")


def _replay(stage: Path, score_content: bytes, run_state: str, raw_quality_hash: str) -> None:
    path = stage / "out/replay.json"
    _require(path.is_file(), f"missing replay summary: {path}")
    replay = _json(path)
    _require(isinstance(replay, dict), "replay.json must be an object")
    _require(replay.get("quality_sha256") == raw_quality_hash, "replay quality hash mismatch")
    _require(replay.get("intrinsic_state_score_sha256") == run_state,
             "replay state/score hash mismatch")
    record = json.loads(score_content)
    _require(replay.get("scores") == record["scores"] and replay.get("kinds") == record["kinds"],
             "replay score/kind traces differ from offline reconstruction")


def _timing_check(stage: Path, events: list[dict[str, Any]] | None = None,
                  warmup_state: tuple[str, str] | None = None,
                  warmup_input_sha256: str | None = None,
                  native_windows_version: dict[str, Any] | None = None,
                  host_attestation: dict[str, Any] | None = None,
                  launch: dict[str, Any] | None = None,
                  controller_name: str | None = None,
                  expected_silence_updates: int | None = None) -> dict[str, Any]:
    path = stage / "out/timing.json"
    _require(path.is_file(), f"missing timing output: {path}")
    value = _json(path)
    _require(isinstance(value, dict), "timing.json must be an object")
    if native_windows_version is not None:
        _require(value.get("native_windows_version") == native_windows_version,
                 "child native Windows version differs from host attestation")
    if host_attestation is not None:
        _require(value.get("clock") == host_attestation.get("timer"),
                 "child process clock differs from host attestation")
        _require(value.get("version") == host_attestation.get("python_version"),
                 "child Python version differs from host attestation")
    if launch is not None:
        _require(value.get("pid") == launch.get("pid") and
                 value.get("creation_time_100ns") == launch.get("creation_time_100ns"),
                 "timing process identity differs from launch identity")
        _require(value.get("affinity_mask") == launch.get("affinity_mask") == 1,
                 "timing affinity differs from launch affinity")
    ticks = value.get("ticks", value.get("per_tick"))
    _require(isinstance(ticks, list) and len(ticks) == TICKS, "timing must have 1024 ticks")
    for index, tick in enumerate(ticks):
        if isinstance(tick, list):
            _require(len(tick) == 8 and tick[0] == index, "timing tick columns are invalid")
            _require(type(tick[1]) is bool, "timing allowed flag is invalid")
            numbers = tick[2:]
            _require(all(x is None or (type(x) is int and x >= 0) for x in numbers),
                     "invalid raw timing column")
            _require(type(tick[2]) is int and type(tick[3]) is int and tick[3] >= tick[2],
                     "guard timing is not monotonic")
            if tick[1]:
                _require(all(type(x) is int and x >= 0 for x in numbers),
                         "untainted tick lacks CPU/wall brackets")
                _require(tick[5] >= tick[4] and tick[7] >= tick[6],
                         "numeric/wall timing is not monotonic")
            else:
                _require(tick[4:] == [None, None, None, None],
                         "quarantined tick contains numeric/wall timing")
        else:
            _require(isinstance(tick, dict), "timing tick must be an object")
            found = 0
            for key in ("numeric_cpu_before_ns", "numeric_cpu_after_ns",
                        "guard_cpu_before_ns", "guard_cpu_after_ns",
                        "numeric_wall_before_ns", "numeric_wall_after_ns",
                        "guard_wall_before_ns", "guard_wall_after_ns"):
                if key in tick:
                    _require(type(tick[key]) is int and tick[key] >= 0, f"invalid raw timing {key}")
                    found += 1
            _require(found >= 4, "timing tick lacks raw CPU/guard brackets")
    if "initialization" in value:
        _require(isinstance(value["initialization"], list) and len(value["initialization"]) == 4,
                 "timing initialization columns are invalid")
        _require(all(type(x) is int and x >= 0 for x in value["initialization"]),
                 "timing initialization contains invalid values")
    else:
        for key in ("init_cpu_ns", "init_wall_ns"):
            _require(key in value and type(value[key]) is int and value[key] >= 0,
                     f"timing missing {key}")
    if "full_run" in value:
        _require(isinstance(value["full_run"], list) and len(value["full_run"]) == 4,
                 "timing full_run columns are invalid")
        _require(all(type(x) is int and x >= 0 for x in value["full_run"]),
                 "timing full_run contains invalid values")
    else:
        _require(type(value.get("full_wall_ns")) is int and value["full_wall_ns"] >= 0,
                 "timing missing full wall")
    memory = value.get("memory")
    if "idle_memory" in value:
        _require(isinstance(value["idle_memory"], dict), "timing missing idle memory")
        _require(isinstance(memory, dict), "timing missing end memory")
        memory = {"baseline": value["idle_memory"], "end": memory}
    else:
        _require(isinstance(memory, dict), "timing missing memory")
        memory = {key: memory.get(key) for key in ("baseline", "end")}
    for key in ("baseline", "end"):
        _require(isinstance(memory.get(key), dict), f"timing missing memory.{key}")
        _require(all(_finite_number(memory[key].get(x)) for x in ("rss", "peak_rss")),
                 f"invalid memory.{key}")
    warmup = value.get("warmup", {})
    _require(warmup.get("discarded") is True, "warmup was not marked discarded")
    _require(warmup.get("ticks") == TICKS, "warmup tick count is not 1024")
    _require(warmup.get("reset_state_sha256") == warmup.get("initial_state_sha256"),
             "warmup state reset is unproven")
    if warmup_state is not None:
        initial_state, final_state = warmup_state
        _require(warmup.get("initial_state_sha256") == initial_state,
                 "warmup initial state differs from frozen controller")
        _require(warmup.get("reset_state_sha256") == initial_state,
                 "warmup reset state differs from frozen controller")
        _require(warmup.get("final_state_sha256") == final_state,
                 "warmup final state differs from frozen controller")
    if warmup_input_sha256 is not None:
        _require(warmup.get("input_sha256") == warmup_input_sha256,
                 "timing warmup input hash differs from canonical bytes")
    init = value.get("initialization")
    full = value.get("full_run")
    if isinstance(init, list) and isinstance(full, list):
        _require(init[1] >= init[0] and init[3] >= init[2],
                 "initialization timing bracket is not monotonic")
        _require(full[1] >= full[0] and full[3] >= full[2],
                 "full-run timing bracket is not monotonic")
        _require(full[0] <= init[0] <= init[1] <= full[1] and
                 full[2] <= init[2] <= init[3] <= full[3],
                 "initialization bracket lies outside full-run bracket")
        if isinstance(ticks[0], list):
            for tick in ticks:
                if tick[1]:
                    _require(full[0] <= tick[2] <= tick[3] <= full[1] and
                             full[2] <= tick[6] <= tick[7] <= full[3],
                             "tick timing lies outside full-run bracket")
    metrics = value.get("metrics")
    if isinstance(ticks[0], list) and isinstance(metrics, dict):
        if events is not None:
            tainted = False
            allowed = []
            for event in events:
                tainted = tainted or event["kind"] == "UNKNOWN"
                allowed.append(not tainted)
            _require([row[1] for row in ticks] == allowed,
                     "timing allowed/taint flags differ from shared guard replay")
        known = [row[5] - row[4] for row in ticks if row[1]]
        guard_total = sum(row[3] - row[2] for row in ticks)
        ordered = sorted(known)
        full = value["full_run"]
        init = value["initialization"]
        expected_metrics = {
            "known_untainted_ticks": len(known),
            "quarantine_ticks": sum(not row[1] for row in ticks),
            "numeric_cpu_ns_raw": sum(known),
            "guard_cpu_ns_raw": guard_total,
            "numeric_and_guard_per_1024_ns_raw": (sum(known) + guard_total) / TICKS,
            "numeric_cpu_per_known_tick_ns_raw": sum(known) / len(known) if known else None,
            "cpu_p99_ns_raw": ordered[99 * (len(ordered) - 1) // 100] if ordered else None,
            "cpu_max_ns_raw": max(ordered) if ordered else None,
            "positive_cpu_delta_gcd_ns": math.gcd(*[x for x in known if x > 0]) if any(x > 0 for x in known) else None,
            "full_run_cpu_per_1024_ns_raw": (full[1] - full[0]) / TICKS,
            "initialization_cpu_ns_raw": init[1] - init[0],
            "initialization_cpu_amortized_1024_ns_raw": (init[1] - init[0]) / TICKS,
            "full_wall_ns": full[3] - full[2],
            "cpu_delta_exceeds_wall_count": sum(row[5] - row[4] > row[7] - row[6] for row in ticks if row[1]),
        }
        for key, expected in expected_metrics.items():
            _require(metrics.get(key) == expected, f"timing metric reconstruction mismatch: {key}")
        _require(metrics.get("incremental_peak_rss") == max(0, value["memory"]["peak_rss"] - value["idle_memory"]["rss"]),
                 "incremental RSS metric mismatch")
        _require(metrics.get("incremental_peak_rss", 0) <= 128 * 1024 * 1024,
                 "incremental RSS ceiling exceeded")
        _require(metrics.get("numeric_violations") == 0,
                 "numeric violation count is nonzero")
        _require(metrics.get("qualified_numeric_cpu_per_tick_ns") is None and
                  metrics.get("qualified_cpu_p99_ns") is None and
                  metrics.get("qualified_cpu_max_ns") is None,
                 "qualified timing output must be null under coarse clock")
        _require(metrics.get("timing_cost_interpretation") == "INCONCLUSIVE" and
                  metrics.get("cost_advantage_claim") is False,
                 "coarse timing must be INCONCLUSIVE without a cost claim")
        if controller_name is not None:
            expected_persistent = 960 if controller_name == "Code" else 192
            expected_working = 1280 if controller_name == "Code" else 704
            _require(metrics.get("persistent_numeric_bytes") == expected_persistent and
                     metrics.get("numeric_working_bytes_upper_bound") == expected_working,
                     "numeric persistent/working byte bounds differ from frozen controller")
        if expected_silence_updates is not None:
            _require(metrics.get("silence_updates") == expected_silence_updates,
                     "timing SILENCE update count differs from quality rows")
    return value


def _isolation_check(root: Path, launches: list[dict[str, Any]], static_forbidden: list[dict[str, Any]],
                     pair_stages: dict[tuple[int, int, str], str]) -> int:
    _require(all(row.get("exit_code") == 0 for row in launches), "failed controller launch")
    previous_stage: str | None = None
    native_access_denied_probes = 0
    for row in launches:
        _require(row.get("capabilities") == [] and row.get("inherited_handles") is False,
                 "launch has capabilities or inherited handles")
        _require(row.get("job_active_process_limit") == 1, "job process limit is not one")
        affinity = row.get("affinity_mask")
        _require(type(affinity) is int and affinity > 0 and affinity & (affinity - 1) == 0,
                 "launch is not pinned to one core")
        creation = row.get("creation_time_100ns")
        _require(type(creation) is int and creation >= 0, "missing process creation identity")
        stage = root / row["stage"]
        proof = root / f"isolation-{stage.name}.json"
        _require(proof.is_file(), f"missing native isolation proof for {stage.name}")
        value = _json(proof)
        denied = value.get("denied", [])
        _require(value.get("status") == "PASS" and value.get("token_is_appcontainer") is True,
                 f"isolation proof failed for {stage.name}")
        _require(len(denied) >= 5 and all(isinstance(item, dict) and item.get("winerror") == 5 for item in denied),
                 f"incomplete ACCESS_DENIED proof for {stage.name}")
        stage_name = row["stage"]
        other_controller = "Fly" if row["controller"] == "Code" else "Code"
        other_name = pair_stages[(row["entry_index"], row["repetition"], other_controller)]
        sibling = root / other_name
        _require(sibling.parent == root and sibling.name.startswith("p-"),
                 f"paired stage escaped destination: {stage_name}")
        extras = [{"path": str(sibling), "directory": True},
                  {"path": str(sibling / "inputs/input.jsonl"), "directory": False}]
        if previous_stage is not None and previous_stage != other_name:
            previous = root / previous_stage
            _require(previous.parent == root and previous.name.startswith("p-"),
                     f"previous stage escaped destination: {stage_name}")
            extras.extend([{"path": str(previous / "inputs"), "directory": True},
                           {"path": str(previous / "out/quality.jsonl.gz"), "directory": False}])
        _require(row.get("extra_forbidden") == extras,
                 f"launch dynamic denial set is not independently derived for {stage_name}")
        expected = []
        specs = list(static_forbidden) + extras
        for item in specs:
            operations = ("open", "list") if item.get("directory") else ("open",)
            expected.extend({"path": str(Path(item["path"])), "operation": operation, "winerror": 5}
                            for operation in operations)
        if expected:
            _require(denied == expected, f"native denial set differs for {stage.name}")
        _require(value.get("read_only_positive_controls") == ["inputs/input.jsonl", "inputs/warmup.jsonl"],
                 f"positive controls differ for {stage.name}")
        sanitized_path = stage / "out/isolation.json"
        _require(sanitized_path.is_file(), f"missing sanitized isolation record for {stage.name}")
        sanitized = _json(sanitized_path)
        _require(sanitized.get("status") == "PASS" and sanitized.get("token_is_appcontainer") is True,
                 f"sanitized isolation proof failed for {stage.name}")
        projected = [{"operation": item["operation"], "probe_index": index, "winerror": 5}
                     for index, item in enumerate(denied)]
        _require(sanitized.get("denied") == projected,
                 f"sanitized denial projection differs for {stage.name}")
        _require(sanitized.get("read_only_positive_controls") == ["inputs/input.jsonl", "inputs/warmup.jsonl"],
                 f"sanitized positive controls differ for {stage.name}")
        # These are the frozen D079 names.  The raw proof is intentionally
        # captured before release, so post-bootstrap/revocation facts belong
        # only to the sanitized record.
        for key in ("probe_metadata_native_denied_after_bootstrap",
                    "host_proof_native_denied",
                    "host_release_channel_native_write_denied"):
            _require(sanitized.get(key) is True, f"sanitized isolation proof lacks {key}: {stage.name}")
        native_access_denied_probes += len(denied)
        previous_stage = stage_name
    return native_access_denied_probes


def _pairs_check(root: Path, entries: list[dict[str, Any]], launches: list[dict[str, Any]], stream_count: int) -> dict[tuple[int, int, str], str]:
    path = root / "pairs.jsonl"
    _require(path.is_file(), "missing host pair-equality proof")
    pairs = [row for row in _rows(path) if row.get("entry_index") in range(stream_count)]
    expected = {(i, r) for i in range(stream_count) for r in range(REPETITIONS)}
    actual = {(row.get("entry_index"), row.get("repetition")) for row in pairs}
    _require(len(pairs) == len(expected) and actual == expected, "pair proof coverage is incomplete")
    launch_by_key = {(row["entry_index"], row["controller"], row["repetition"]): row for row in launches}
    pair_stages: dict[tuple[int, int, str], str] = {}
    for row in pairs:
        i, repetition = row["entry_index"], row["repetition"]
        _require(row.get("whole_stream_pin") == entries[i]["pin"] and row.get("ticks") == TICKS,
                 "pair proof stream pin/count mismatch")
        _require(row.get("per_tick_bytes_equal_before_execution") is True,
                 "pair proof lacks pre-execution per-tick equality")
        stage_names = row.get("stages")
        _require(isinstance(stage_names, dict) and set(stage_names) == set(CONTROLLERS),
                 "pair proof lacks both controller stages")
        paths = [root / stage_names[c] / "inputs/input.jsonl" for c in CONTROLLERS]
        _require(all(p.is_file() for p in paths) and paths[0].read_bytes() == paths[1].read_bytes(),
                 "paired input bytes differ")
        for controller in CONTROLLERS:
            launch = launch_by_key[(i, controller, repetition)]
            _require(launch.get("stage") == stage_names[controller], "pair stage does not match launch map")
            key = (i, repetition, controller)
            _require(key not in pair_stages, "duplicate pair stage mapping")
            pair_stages[key] = stage_names[controller]
    return pair_stages


def _registry_check(preflight: dict[str, Any], entries: list[dict[str, Any]], stream_count: int) -> None:
    """Check host identity mapping against the frozen D074 registry only."""
    d74 = _json(REPO / "experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json")
    path_value = str(Path(d74["dataset_paths"][0]) / "split-registry.json")
    expected_pin = d74.get("artifacts", {}).get("split-registry.json")
    descriptor = preflight.get("frozen_registry") or preflight.get("registry")
    if descriptor is not None:
        _require(isinstance(descriptor, dict), "preflight registry descriptor is malformed")
        supplied_path = descriptor.get("path") or descriptor.get("original")
        supplied_pin = descriptor.get("pin") or descriptor.get("registry_pin")
        _require(supplied_path == path_value and supplied_pin == expected_pin,
                 "preflight registry redirects away from canonical D074 registry")
    path = Path(path_value)
    _require(path.is_file(), "frozen D074 registry is unavailable")
    if expected_pin:
        _require(pin(path) == {key: expected_pin[key] for key in ("bytes", "sha256")},
                 "frozen D074 registry pin mismatch")
    registry = _json(path)
    frozen = [row for row in registry.get("streams", []) if row.get("split") == "dev"]
    _require(len(frozen) == STREAMS, "frozen D074 dev registry does not have 336 streams")
    _require(stream_count <= len(frozen), "stage contains more entries than frozen registry")
    for actual, expected in zip(entries, frozen[:stream_count]):
        for key in ("family", "run", "member"):
            _require(actual.get(key) == expected.get(key), f"mutable host identity differs for {key}")
        expected_files = expected.get("files", {})
        contestant_paths = [name for name in expected_files if name.startswith("dev/contestant/")]
        _require(len(contestant_paths) == 1, "D074 registry contestant path is ambiguous")
        contestant_path = contestant_paths[0]
        if "contestant_path" in actual:
            _require(actual["contestant_path"] == contestant_path,
                     "mutable host contestant path differs from D074 registry")
        registry_pin = expected_files[contestant_path]
        if registry_pin.get("bytes") is not None and registry_pin.get("sha256") is not None:
            _require(actual["pin"] == registry_pin, "mutable host input pin differs from D074 registry")


def _canonical_warmup() -> tuple[bytes, dict[str, Any]]:
    """Load only the pinned dev stream used by the prescribed discarded warmup."""
    d74 = _json(REPO / "experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json")
    registry_path = Path(d74["dataset_paths"][0]) / "split-registry.json"
    registry = _json(registry_path)
    stream = next((row for row in registry.get("streams", [])
                   if row.get("split") == "dev" and row.get("family") == "F01"
                   and row.get("run") == 0 and row.get("member") == "regular"), None)
    _require(isinstance(stream, dict), "canonical D074 F01/run0 warmup stream is missing")
    files = [name for name in stream.get("files", {}) if name == "dev/contestant/F01-0-regular.jsonl"]
    _require(len(files) == 1, "canonical warmup contestant path is ambiguous")
    expected_pin = stream["files"][files[0]]
    path = registry_path.parent / files[0]
    _require(pin(path) == expected_pin, "canonical D074 warmup stream pin mismatch")
    data = path.read_bytes()
    return data, expected_pin


def _host_and_source_check(root: Path, preflight: dict[str, Any], launches: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    attestation = preflight.get("host_attestation")
    _require(isinstance(attestation, dict), "missing host attestation")
    _require(preflight.get("host_attestation_captured_before_first_launch") is True,
             "host attestation was not captured before the first launch")
    for key in ("cpu", "machine", "os", "python_version", "native_windows_version", "timer"):
        _require(key in attestation, f"host attestation lacks {key}")
    _require(attestation.get("controller_affinity_mask") == 1,
             "host attestation affinity is not one core")
    native = attestation["native_windows_version"]
    _require(isinstance(native, dict) and all(key in native for key in
                                               ("major", "minor", "build", "platform_id", "service_pack")),
             "host native Windows version attestation is incomplete")
    timer = attestation["timer"]
    _require(isinstance(timer, dict) and timer.get("implementation") == "GetProcessTimes()"
             and timer.get("monotonic") is True, "host process timer attestation is invalid")
    source_pins = preflight.get("source_pins")
    _require(isinstance(source_pins, dict) and source_pins, "missing source snapshot pins")
    normalized = {str(key).replace("\\", "/"): value for key, value in source_pins.items()}
    for relative, expected in normalized.items():
        source = REPO / relative
        _require(source.is_file() and pin(source) == expected,
                 f"current source differs from preflight snapshot: {relative}")
    snapshot_root = root / "source-snapshot"
    expected_snapshot = set(normalized)
    actual_snapshot = {str(path.relative_to(snapshot_root)).replace("\\", "/")
                       for path in snapshot_root.rglob("*") if path.is_file()} if snapshot_root.is_dir() else set()
    _require(actual_snapshot == expected_snapshot, "source-snapshot file set differs from preflight pins")
    for relative, expected in normalized.items():
        snapshot = snapshot_root / relative
        _require(snapshot.is_file() and pin(snapshot) == expected,
                 f"retained source snapshot differs: {relative}")
    _require(preflight.get("runtime_catalog_equals_frozen_D079") is True,
             "runtime catalog is not marked equal to frozen D079")
    runtime_pins = preflight.get("runtime_pins")
    _require(isinstance(runtime_pins, dict) and runtime_pins, "missing runtime catalog pins")
    runtime_root = root / "runtime"
    d79_checkpoint = _json(REPO / "experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json")
    d79_preflight = REPO / "experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/preflight.json"
    d79_pin = d79_checkpoint.get("committed_evidence_pins", {}).get("preflight.json")
    _require(d79_pin is not None and pin(d79_preflight) == d79_pin,
             "frozen D079 runtime preflight pin mismatch")
    trusted_runtime = _json(d79_preflight).get("host", {}).get("runtime")
    _require(isinstance(trusted_runtime, dict) and trusted_runtime, "frozen D079 runtime catalog is missing")
    normalize_runtime = lambda mapping: {
        str(key).replace("\\", "/").removeprefix("runtime/"): value
        for key, value in mapping.items()
    }
    expected_runtime = normalize_runtime(trusted_runtime)
    supplied_runtime = normalize_runtime(runtime_pins)
    _require(supplied_runtime == expected_runtime,
             "preflight runtime pins redirect from frozen D079 catalog")
    actual_runtime = {str(path.relative_to(runtime_root)).replace("\\", "/")
                      for path in runtime_root.rglob("*") if path.is_file()} if runtime_root.is_dir() else set()
    _require(actual_runtime == set(expected_runtime), "runtime catalog contains missing or extra files")
    for relative, expected in expected_runtime.items():
        runtime_file = runtime_root / relative
        _require(runtime_file.is_file() and pin(runtime_file) == expected,
                 f"frozen D079 runtime mismatch: {relative}")
    if launches is not None:
        for launch in launches:
            code_root = root / launch["stage"] / "code"
            _require(code_root.is_dir(), f"missing staged source directory: {launch['stage']}")
            expected_stage_names = {"a5_s50_probe.py", "a5_s60_benchmark_worker.py",
                                    "benchmark.py", "measurement.py", "payload.py"}
            actual_stage_names = {path.name for path in code_root.rglob("*") if path.is_file()}
            _require(actual_stage_names == expected_stage_names,
                     f"staged source file set differs: {launch['stage']}")
            for staged in code_root.rglob("*"):
                if not staged.is_file():
                    continue
                staged_source_names = {staged.name}
                if staged.name == "measurement.py":
                    staged_source_names.add("a5_s60_measurement.py")
                candidates = [expected for relative, expected in normalized.items()
                              if Path(relative).name in staged_source_names]
                _require(len(candidates) == 1 and pin(staged) == candidates[0],
                         f"staged source copy differs: {launch['stage']}/{staged.name}")
    return native


def _frozen_forbidden(root: Path) -> list[dict[str, Any]]:
    """Rebuild the static probe list from frozen D074/D076/D077/D079 inputs."""
    sys.path.insert(0, str(REPO / "scripts/a5_s60"))
    from a5_s60_timer_probe import forbidden_paths  # noqa: PLC0415
    d79 = _json(REPO / "experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json")
    d77 = _json(REPO / "experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/checkpoint.json")
    probes = forbidden_paths(root, d77, d79)
    probes.extend({"path": str(root / filename), "directory": False}
                  for filename in ("preflight.json", "launches.jsonl", "pairs.jsonl", "progress.json"))
    return probes


def _completion_check(root: Path, *, smoke: bool, stream_count: int, launches: list[dict[str, Any]]) -> None:
    if smoke:
        return
    complete_path = root / "complete.json"
    _require(complete_path.is_file(), "full verification requires complete.json")
    complete = _json(complete_path)
    _require(complete.get("processes") == STREAMS * REPETITIONS * len(CONTROLLERS) and
             complete.get("dev_streams") == STREAMS and complete.get("repetitions") == REPETITIONS,
             "complete.json coverage counts are not 3360/336/5")
    _require(complete.get("S70_execution") is False and
             complete.get("locked_contents_opened") is False,
             "complete.json permits locked or S70 execution")
    _require(complete.get("preflight_pin") == pin(root / "preflight.json") and
             complete.get("launches_pin") == pin(root / "launches.jsonl"),
             "complete.json manifest pins do not match outputs")


def _warmup_states(data: bytes) -> dict[str, tuple[str, str]]:
    expected: dict[str, tuple[str, str]] = {}
    lines = data.splitlines(keepends=True)
    _require(len(lines) == TICKS, "canonical warmup must contain 1024 lines")
    for controller_name in CONTROLLERS:
        controller, theta = _controller(controller_name)
        initial = hashlib.sha256(controller.state_bytes()).hexdigest()
        for k, line in enumerate(lines):
            event = decode(line)
            _require(event["k"] == k and event["kind"] == "OBS",
                     "canonical warmup contains a non-OBS or nonconsecutive event")
            controller.step(event, theta)
        final = hashlib.sha256(controller.state_bytes()).hexdigest()
        expected[controller_name] = (initial, final)
    return expected


def verify(root: Path, *, smoke: bool = False, smoke_prefix: int | None = None) -> dict[str, Any]:
    root = root.resolve()
    preflight = _json(root / "preflight.json")
    for relative, expected in FROZEN_SOURCE.items():
        _require(pin(REPO / relative) == expected, f"frozen source changed: {relative}")
    _require(preflight.get("protocol_sha256") == "797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739",
             "protocol pin is not frozen A5 Protocol V1")
    _require(preflight.get("repetitions") == REPETITIONS and preflight.get("locked_contents_opened") is False,
             "preflight repetition/locked-content contract failed")
    _require(preflight.get("locked_contents_opened") is False, "preflight opened locked content")
    static_forbidden = _frozen_forbidden(root)
    _require(preflight.get("forbidden") == static_forbidden,
             "preflight forbidden probes differ from frozen reconstruction")
    entries = preflight.get("entries")
    _require(isinstance(entries, list), "preflight entries must be a list")
    full_stream_count = len(entries)
    _require(full_stream_count == STREAMS or (smoke and 1 <= full_stream_count < STREAMS),
             "preflight must contain all 336 dev entries (or an explicitly requested smoke subset)")
    if smoke_prefix is not None:
        _require(full_stream_count == STREAMS and smoke and 1 <= smoke_prefix < STREAMS,
                 "smoke prefix requires a full 336-entry preflight")
        entries = entries[:smoke_prefix]
    stream_count = len(entries)
    _require(stream_count == STREAMS or (smoke and 1 <= stream_count < STREAMS),
             "expected 336 dev entries (or an explicitly requested smoke subset)")
    _require([x.get("legacy_file") for x in entries] == [f"{i:03d}.jsonl" for i in range(stream_count)],
             "legacy ordinal files are not exact ordered 000..335")
    for entry in entries:
        _require(all(key in entry for key in ("family", "run", "member", "original", "pin", "tick_sha256")),
                 "entry lacks host-only identity mapping")
        _require(entry["member"] in ("regular", "jitter", "twin"), "invalid stream member")
        _require(len(entry["tick_sha256"]) == TICKS, "entry tick hash count is not 1024")
    _registry_check(preflight, entries, stream_count)
    warmup = preflight.get("warmup")
    _require(isinstance(warmup, dict) and "pin" in warmup, "missing frozen warmup pin")
    warmup_bytes, warmup_pin = _canonical_warmup()
    _require(warmup.get("pin") == warmup_pin, "preflight warmup pin differs from canonical D074 stream")
    warmup_state = _warmup_states(warmup_bytes)
    launches = _rows(root / "launches.jsonl")
    if smoke_prefix is not None:
        launches = [row for row in launches if row.get("entry_index") in range(stream_count)]
    native_windows_version = _host_and_source_check(root, preflight, launches)
    _completion_check(root, smoke=smoke, stream_count=stream_count, launches=launches)
    expected_keys = {(i, c, r) for i in range(stream_count) for r in range(REPETITIONS) for c in CONTROLLERS}
    actual_keys = {(x.get("entry_index"), x.get("controller"), x.get("repetition")) for x in launches}
    _require(actual_keys == expected_keys and len(launches) == len(expected_keys), "launch coverage/order is incomplete or duplicated")
    expected_launch_order = []
    for i, entry in enumerate(entries):
        for repetition in range(REPETITIONS):
            expected_launch_order.extend((i, controller, repetition)
                                         for controller in _frozen_order(entry["family"], entry["run"], repetition))
    actual_launch_order = [(row.get("entry_index"), row.get("controller"), row.get("repetition"))
                           for row in launches]
    _require(actual_launch_order == expected_launch_order,
             "launch order does not match frozen Section 8 recipe")
    stage_names = [row.get("stage") for row in launches]
    _require(all(isinstance(name, str) and name.startswith("p-") for name in stage_names),
             "stage identity is not opaque host-generated")
    _require(len(set(stage_names)) == len(stage_names), "stage directory reused across launches")
    process_ids = [(row.get("pid"), row.get("creation_time_100ns")) for row in launches]
    _require(len(set(process_ids)) == len(process_ids), "process identity reused without a fresh creation time")
    pair_stages = _pairs_check(root, entries, launches, stream_count)
    native_access_denied_probes = _isolation_check(root, launches, static_forbidden, pair_stages)
    by_key = {(x["entry_index"], x["controller"], x["repetition"]): x for x in launches}
    fingerprints: dict[tuple[int, str, int], tuple[str, str, str, str, str]] = {}
    # Keep only compact metrics after validating each raw timing trace.  The
    # raw 1024-tick arrays are deliberately discarded before the next stage.
    timings: dict[tuple[int, str, int], dict[str, Any]] = {}
    replay_cache: dict[tuple[int, str, str], dict[str, Any]] = {}
    frozen_numeric_rows_reconstructed = 0
    unknown_rows = 0
    scheduler_denial_rows = 0
    silence_numeric_updates = 0
    aggregate = {controller: [hashlib.sha256(), hashlib.sha256(), hashlib.sha256()]
                 for controller in CONTROLLERS}
    for i, entry in enumerate(entries):
        for controller in CONTROLLERS:
            cache_key = (i, controller, entry["pin"]["sha256"])
            for repetition in range(REPETITIONS):
                launch = by_key[(i, controller, repetition)]
                stage = root / launch["stage"]
                _require(stage.is_dir() and stage.parent == root, "stage path escaped destination")
                _verify_warmup(stage, warmup, warmup_bytes)
                rows, raw_quality_hash = _read_quality(stage)
                _, events = _events(stage, entry)
                scheduler_denial_rows += sum(bool(row.get("denied", row.get("denial", False))) for row in rows)
                silence_numeric_updates += sum(row.get("kind") == "SILENCE" and row.get("score") is not None
                                               for row in rows)
                unknown_rows += sum(row.get("kind") == "UNKNOWN" for row in rows)
                if repetition == 0:
                    score_content, run_state, legacy_quality_hash, no_file_hash, legacy_rows = _verify_rows(
                        stage, entry, controller, rows, events)
                    frozen_numeric_rows_reconstructed += TICKS
                else:
                    _require(cache_key in replay_cache, "missing rep0 replay cache for repetition")
                    cached = replay_cache[cache_key]
                    _require_repetition_quality_identity(cached["raw_quality_hash"], raw_quality_hash)
                    score_content = cached["score_content"]
                    run_state = cached["run_state"]
                    no_file_hash = cached["no_file_hash"]
                    legacy_rows = []
                _replay(stage, score_content, run_state, raw_quality_hash)
                if repetition == 0:
                    # Populate only after the complete frozen rep0 replay and
                    # its worker replay summary have both been validated.
                    replay_cache[cache_key] = {
                        "score_content": score_content,
                        "run_state": run_state,
                        "raw_quality_hash": raw_quality_hash,
                        "no_file_hash": no_file_hash,
                    }
                record = json.loads(score_content)
                trace_hash = hashlib.sha256(canonical({
                    "scores": record["scores"], "kinds": record["kinds"]
                })).hexdigest()
                fingerprints[(i, controller, repetition)] = (
                    hashlib.sha256(score_content).hexdigest(), run_state, raw_quality_hash,
                    trace_hash, no_file_hash)
                if repetition == 0:
                    aggregate[controller][0].update(score_content)
                    aggregate[controller][1].update(bytes.fromhex(run_state))
                    for legacy in legacy_rows:
                        aggregate[controller][2].update(canonical(legacy))
                expected_silence_updates = sum(row.get("kind") == "SILENCE" and row.get("score") is not None
                                               for row in rows)
                checked_timing = _timing_check(
                    stage, events, warmup_state[controller], warmup_pin["sha256"],
                    native_windows_version, preflight["host_attestation"], launch,
                    controller, expected_silence_updates)
                compact_metrics = dict(checked_timing.get("metrics", {}))
                idle_memory = checked_timing.get("idle_memory") or {}
                end_memory = checked_timing.get("memory") or {}
                compact_metrics.update({
                    "baseline_rss": idle_memory.get("rss"),
                    "end_rss": end_memory.get("rss"),
                    "peak_rss": end_memory.get("peak_rss"),
                })
                timings[(i, controller, repetition)] = {
                    "metrics": compact_metrics,
                    "clock": checked_timing.get("clock"),
                    "clock_resolution_ns": checked_timing.get("clock_resolution_ns"),
                    "memory": checked_timing.get("memory"),
                    "idle_memory": checked_timing.get("idle_memory"),
                }
        print(f"verified dev streams {i + 1}/{stream_count}", file=sys.stderr, flush=True)
    # Five fresh repetitions are byte-identical per run/controller.
    for i in range(stream_count):
        for controller in CONTROLLERS:
            baseline = fingerprints[(i, controller, 0)]
            for repetition in range(1, REPETITIONS):
                _require(fingerprints[(i, controller, repetition)][0:4] == baseline[0:4],
                         f"repetition {repetition} differs for {i}/{controller}")
    # F11 regular/twin rows must be identical for every controller/repetition.
    f11_comparisons = 0
    for i, entry in enumerate(entries):
        if entry["family"] != "F11" or entry["member"] not in ("jitter", "twin"):
            continue
        regular = next(j for j, e in enumerate(entries) if e["family"] == "F11" and e["run"] == entry["run"] and e["member"] == "regular")
        for controller in CONTROLLERS:
            for repetition in range(REPETITIONS):
                # File metadata is host-side and intentionally excluded from
                # the twin comparison: compare decompressed bytes, state and
                # score/kind traces from the controller payload itself.
                left, right = fingerprints[(i, controller, repetition)], fingerprints[(regular, controller, repetition)]
                _require((left[1], left[2], left[3]) == (right[1], right[2], right[3]),
                         f"F11 twin differs for run {entry['run']}/{controller}")
                f11_comparisons += 1
    # Aggregate the canonical legacy streams once (rep 0) and match D077/D079.
    result_hashes: dict[str, dict[str, str]] = {}
    if not smoke:
        for controller in CONTROLLERS:
            score_digest, state_digest, quality_digest = aggregate[controller]
            actual = {"score": score_digest.hexdigest(), "state": state_digest.hexdigest(), "quality": quality_digest.hexdigest()}
            _require(actual == LEGACY[controller], f"accepted {controller} replay hashes differ: {actual}")
            result_hashes[controller] = actual
    coarse = any(
        (isinstance(value.get("clock"), dict) and float(value["clock"].get("resolution", 0.0)) >= 0.015625)
        or (value.get("clock_resolution_ns") or 0) >= 15_625_000
        or value.get("metrics", {}).get("timing_cost_interpretation") == "INCONCLUSIVE"
        for value in timings.values() if isinstance(value, dict)
    )
    timing_medians: dict[str, dict[str, Any]] = {}
    for i in range(stream_count):
        for controller in CONTROLLERS:
            samples = [timings[(i, controller, repetition)]["metrics"] for repetition in range(REPETITIONS)]
            _require(len(samples) == REPETITIONS, "timing repetition sample count is not five")
            median = lambda key: sorted(sample[key] for sample in samples)[2]
            timing_medians[f"{i}:{controller}"] = {
                "numeric_cpu_ns_raw": median("numeric_cpu_ns_raw"),
                "numeric_cpu_per_known_tick_ns_raw": median("numeric_cpu_per_known_tick_ns_raw"),
                "guard_cpu_ns_raw": median("guard_cpu_ns_raw"),
                "cpu_p99_ns_raw": median("cpu_p99_ns_raw"),
                "cpu_max_ns_raw": median("cpu_max_ns_raw"),
                "numeric_and_guard_per_1024_ns_raw": median("numeric_and_guard_per_1024_ns_raw"),
                "full_run_cpu_per_1024_ns_raw": median("full_run_cpu_per_1024_ns_raw"),
                "full_wall_ns": median("full_wall_ns"),
                "initialization_cpu_ns_raw": median("initialization_cpu_ns_raw"),
                "initialization_cpu_amortized_1024_ns_raw": median("initialization_cpu_amortized_1024_ns_raw"),
                "baseline_rss": median("baseline_rss"),
                "end_rss": median("end_rss"),
                "peak_rss": median("peak_rss"),
                "incremental_peak_rss": median("incremental_peak_rss"),
                "incremental_peak_rss_max": max(sample["incremental_peak_rss"] for sample in samples),
            }
            _require(all(sample.get("incremental_peak_rss", 0) <= 128 * 1024 * 1024 for sample in samples),
                     "incremental RSS ceiling exceeded")
            if not coarse:
                _require(all(sample.get("cpu_p99_ns_raw") <= 10_000_000 and sample.get("cpu_max_ns_raw") <= 100_000_000
                             for sample in samples), "CPU tick ceiling exceeded")
    return {"status": "SMOKE_PASS" if smoke else "PASS", "scope": "S60 dev-only offline verification",
            "streams": stream_count,
            "controllers": list(CONTROLLERS), "repetitions": REPETITIONS,
            "processes_verified": len(launches),
            "frozen_numeric_rows_reconstructed": frozen_numeric_rows_reconstructed,
            "full_scope_frozen_numeric_rows": STREAMS * TICKS * len(CONTROLLERS),
            "native_access_denied_probes": native_access_denied_probes,
            "scheduler_denial_rows": scheduler_denial_rows,
            "silence_numeric_updates": silence_numeric_updates,
            "quality_rows": stream_count * TICKS * len(CONTROLLERS),
            "quality_rows_verified": stream_count * TICKS * len(CONTROLLERS) * REPETITIONS,
            "full_scope_quality_rows": STREAMS * TICKS * len(CONTROLLERS) * REPETITIONS,
            "quality_repetition_method": "rep0_frozen_replay_plus_exact_decompressed_sha256_for_repetitions_1_to_4",
            "warmup_rows_discarded": stream_count * TICKS * len(CONTROLLERS) * REPETITIONS,
            "accepted_legacy_hashes": result_hashes if not smoke else None,
            "timing_medians": timing_medians,
            "f11_twins": f11_comparisons > 0,
            "f11_twins_tested": f11_comparisons,
            "unknown_rows_tested": unknown_rows,
            "unknown_no_update_reset": unknown_rows > 0,
            "timing_result": "INCONCLUSIVE" if coarse else "RECORDED",
            "locked_contents_opened": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--smoke", action="store_true",
                        help="verify a broker smoke subset without full-336 accepted hash claims")
    parser.add_argument("--smoke-prefix", type=int, default=None,
                        help="verify the completed first N streams from a full broker artifact")
    args = parser.parse_args()
    result = verify(args.root, smoke=args.smoke, smoke_prefix=args.smoke_prefix)
    with args.output.open("xb") as stream:
        stream.write(canonical(result))
    print(json.dumps(result, sort_keys=True))
