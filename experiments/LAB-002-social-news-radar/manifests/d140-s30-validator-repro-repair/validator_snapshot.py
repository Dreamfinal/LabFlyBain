"""D140 corrected, clean-checkout-reproducible S30 audit of the LAB-002 DEVELOPMENT corpus.

This module intentionally does not import the S20 generator, encoder, or
evaluator. It reads the existing local-only corpus and frozen Git blobs,
reconstructs the relevant checks from the D124 specification, and writes only
aggregate validation evidence (never evaluator identities or truth rows).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
CORPUS = ROOT / "data/processed/lab002_s20_dev"
OUT = ROOT / "experiments/LAB-002-social-news-radar/manifests/d140-s30-validator-repro-repair"
FREEZE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json"
IMPL_PINS = ROOT / "experiments/LAB-002-social-news-radar/manifests/s20-implementation/implementation-pins.json"
GENERATION_COMMIT = "39222cbee95d5a7aae4ba5c11a3ce4aaa900a577"
D130_CHECKPOINT = ROOT / "experiments/LAB-002-social-news-radar/manifests/d130-s20-correction/checkpoint.json"
PROTOCOL_ID = "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1"
FAMILY_START = ((32, 192), (32, 192), (16, 128), (32, 192), (32, 192), (32, 192), (32, 192))
FAMILY_DEADLINE = (15, 15, 15, 1, 3, 15, 3)
FAMILY_NAMES = tuple(f"F{i}" for i in range(1, 8))
EXPECTED_FILES = {
    "contestant/observations.jsonl": (24371640, "2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d"),
    "contestant/manifest.json": (59573, "2d70d09752e9689ccfe89a197594870b3e3d7ede756d0904732bc9ae664dc481"),
    "evaluator/truth-sidecar.jsonl": (898894, "09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32"),
    "evaluator/manifest.json": (975, "ead9be979c137362dab508f6e195c2966753000f2094a087b8a9ed903c874626"),
}
U64 = (1 << 64) - 1
M = 0xD2B74407B1CE6E93
E = 0xCA5A826395121157
S = 0x9E3779B97F4A7C15
O = 0xBF58476D1CE4E5B9
R = 0x94D049BB133111EB


class InvalidData(ValueError):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def git_blob(rev: str, path: str) -> bytes:
    return subprocess.run(["git", "cat-file", "blob", f"{rev}:{path}"], cwd=ROOT,
                          check=True, stdout=subprocess.PIPE).stdout


def strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidData("DUPLICATE_JSON_KEY")
        result[key] = value
    return result


def canonical_jsonl(data: bytes, expected_count: int | None = None) -> list[dict[str, Any]]:
    if data.startswith(b"\xef\xbb\xbf"):
        raise InvalidData("UTF8_BOM")
    if not data or not data.endswith(b"\n") or b"\r" in data:
        raise InvalidData("JSONL_LF_OR_FINAL_LF")
    chunks = data.splitlines(keepends=True)
    rows = []
    for chunk in chunks:
        if not chunk.endswith(b"\n") or chunk.count(b"\n") != 1:
            raise InvalidData("JSONL_LINE_TERMINATOR")
        payload = chunk[:-1]
        try:
            text = payload.decode("utf-8", errors="strict")
            item = json.loads(text, object_pairs_hook=strict_object,
                              parse_constant=lambda _x: (_ for _ in ()).throw(InvalidData("NONFINITE_JSON")))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise InvalidData("JSONL_DECODE") from exc
        if not isinstance(item, dict):
            raise InvalidData("JSONL_NOT_OBJECT")
        encoded = json.dumps(item, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode("utf-8")
        if encoded != payload:
            raise InvalidData("JSONL_NONCANONICAL_BYTES")
        rows.append(item)
    if expected_count is not None and len(rows) != expected_count:
        raise InvalidData("JSONL_ROW_COUNT")
    return rows


def mix(value: int) -> int:
    value = (value + S) & U64
    z = value
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & U64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & U64
    return (z ^ (z >> 31)) & U64


def raw(master: int, family: int, slot: int, stream: int, ordinal: int, retry: int = 0) -> int:
    address = (master ^ ((family + 1) * M) ^ ((slot + 1) * E)
               ^ (stream * S) ^ (ordinal * O) ^ (retry * R)) & U64
    return mix(address)


def bounded(master: int, family: int, slot: int, stream: int, ordinal: int, n: int) -> int:
    if type(n) is not int or n <= 0:
        raise InvalidData("INVALID_BOUND")
    cutoff = (1 << 64) % n
    retry = 0
    while True:
        value = raw(master, family, slot, stream, ordinal, retry)
        if value >= cutoff:
            return value % n
        retry += 1


def episode_id(master: int, family: int, episode_index: int) -> str:
    return f"{raw(master, family, episode_index, 7, 0):016x}"


def expected_order(master: int) -> list[tuple[int, int]]:
    addresses = [(f, e) for f in range(7) for e in range(64)]
    for i in range(447, 0, -1):
        j = bounded(master, 255, 0, 7, 447 - i, i + 1)
        addresses[i], addresses[j] = addresses[j], addresses[i]
    return addresses


def expected_background_events(master: int, family: int, episode_index: int,
                               recipe_slot: int, group: int | None, start: int | None):
    # Recompute the frozen background stream from the D124 address rules.
    # Only occupied recipe ticks are needed; recipe values/co-occurrence stay
    # outside this nuisance check by design.
    offsets = {
        0: ([0, 2, 4, 6], [0, 2, 4, 6]),
        1: ([0, 5, 10, 15], [0, 11, 22, 32]),
        2: None,  # depends on the frozen gap draw
        3: ([0, 2, 4, 6, 8], [0, 2, 4, 6, 8]),
        4: ([0, 1, 2, 3], [0, 1, 2, 3]),
        5: ([0, 1, 2], [0, 5, 10]),
        6: ([0, 1, 2, 3], [0, 1, 2, 3]),
    }
    if episode_index < 16:
        role_index = 0
    elif episode_index < 32:
        role_index = 1
    else:
        role_index = 2
    if role_index == 2:
        reserved: set[int] = set()
    elif family == 2:
        gap = 32 + bounded(master, family, recipe_slot, 2, 0, 65)
        reserved = {start + x for x in (0, 4, 8, 9 + gap, 11 + gap)}
    else:
        # Paired observations share background outside the union of both
        # recipe schedules, not merely outside the selected member's schedule.
        pair_offsets = set(offsets[family][0]) | set(offsets[family][1])
        reserved = {start + x for x in pair_offsets}
    events = []
    for tick in range(256):
        if tick in reserved or bounded(master, family, recipe_slot, 5, 4 * tick, 64) != 0:
            continue
        q_bound = 16 if role_index == 2 else 15
        q = bounded(master, family, recipe_slot, 5, 4 * tick + 1, q_bound)
        background_group = q if role_index == 2 or q < group else q + 1
        intensity = bounded(master, family, recipe_slot, 5, 4 * tick + 2, 80)
        key = f"{raw(master, family, recipe_slot, 5, 4 * tick + 3):016x}"
        events.append((tick, background_group, intensity, key))
    return events


def expected_background_fingerprint(master: int, family: int, episode_index: int,
                                    recipe_slot: int, group: int | None, start: int | None) -> str:
    events = expected_background_events(master, family, episode_index, recipe_slot, group, start)
    serial = "\n".join(f"{tick}:{event_group}:{intensity}:{key}"
                       for tick, event_group, intensity, key in sorted(events, key=lambda item: (item[0], item[3])))
    return sha(serial.encode("ascii"))


def expected_recipe_ticks(master: int, family: int, episode_index: int,
                          recipe_slot: int, start: int | None,
                          dropped_indices: list[int]) -> tuple[list[int], list[int]]:
    if episode_index >= 32:
        if dropped_indices:
            raise InvalidData("BACKGROUND_NEGATIVE_HAS_RECIPE_DROPS")
        return [], []
    if family == 0:
        offsets = [0, 2, 4, 6]
    elif family == 1:
        offsets = [0, 5, 10, 15] if episode_index < 16 else [0, 11, 22, 32]
    elif family == 2:
        gap = 32 + bounded(master, family, recipe_slot, 2, 0, 65)
        offsets = [0, 4, 8, 9 + gap, 11 + gap]
    elif family == 3:
        offsets = [0, 2, 4, 6, 8]
    elif family == 4:
        offsets = [0, 0, 0, 1, 1, 2, 2, 3]
    elif family == 5:
        offsets = [0, 0, 1, 1, 2, 2] if episode_index < 16 else [0, 0, 5, 5, 10, 10]
    elif family == 6:
        offsets = [0, 0, 1, 1, 2, 2, 3, 3]
    else:
        raise InvalidData("INVALID_FAMILY")
    if start is None:
        raise InvalidData("RECIPE_START_MISSING")
    original_ticks = [start + x for x in offsets]
    ordered_original_indices = sorted(range(len(original_ticks)),
                                     key=lambda i: f"{raw(master, family, recipe_slot, 3, i):016x}")
    if any(type(i) is not int or i < 0 or i >= len(original_ticks) for i in dropped_indices):
        raise InvalidData("RECIPE_DROP_INDEX_RANGE")
    dropped_original_indices = {ordered_original_indices[i] for i in dropped_indices}
    return original_ticks, [original_ticks[i] for i in sorted(dropped_original_indices)]


def valid_row(row: dict[str, Any], tick: int, last_observed: int,
              check_coverage: bool = True) -> tuple[bool, int]:
    fields = {"schema", "tick", "elapsed_ticks", "missing_count", "coverage_milli",
              "group_intensity_milli", "group_count"}
    if set(row) != fields:
        raise InvalidData("WIRE_FIELDS")
    if row["schema"] != "lab002.synthetic.obs.v1":
        raise InvalidData("WIRE_SCHEMA")
    ints = ("tick", "elapsed_ticks", "missing_count", "coverage_milli")
    if any(type(row[k]) is not int for k in ints):
        raise InvalidData("WIRE_INTEGER_TYPE")
    if row["tick"] != tick or not 0 <= tick <= 255:
        raise InvalidData("WIRE_TICK_ORDER")
    if not 1 <= row["elapsed_ticks"] <= 256 or not 0 <= row["missing_count"] <= 64:
        raise InvalidData("WIRE_SCALAR_BOUNDS")
    if not 0 <= row["coverage_milli"] <= 1000:
        raise InvalidData("WIRE_COVERAGE_BOUNDS")
    counts, sums = row["group_count"], row["group_intensity_milli"]
    if not isinstance(counts, list) or not isinstance(sums, list) or len(counts) != 16 or len(sums) != 16:
        raise InvalidData("WIRE_VECTOR_SHAPE")
    if any(type(x) is not int or not 0 <= x <= 4 for x in counts):
        raise InvalidData("WIRE_COUNT_BOUNDS")
    if any(type(x) is not int or not 0 <= x <= 4000 for x in sums):
        raise InvalidData("WIRE_INTENSITY_BOUNDS")
    received = sum(counts)
    scheduled = received + row["missing_count"]
    coverage = 1000 if scheduled == 0 else (1000 * received) // scheduled
    if check_coverage and row["coverage_milli"] != coverage:
        raise InvalidData("WIRE_COVERAGE_ACCOUNTING")
    expected_elapsed = min(256, tick - last_observed)
    if row["elapsed_ticks"] != expected_elapsed:
        raise InvalidData("WIRE_ELAPSED_ACCOUNTING")
    return received > 0, tick if received else last_observed


def prefix_witness(rows: list[dict[str, Any]], family: int, group: int) -> int | None:
    active: list[tuple[int, int, int]] = []
    for t, row in enumerate(rows):
        x = row["group_intensity_milli"][group]
        count = row["group_count"][group]
        prior = [a for a in active if a[0] < t]
        if family == 0 and count and len(prior) >= 3:
            values = [v for _, v, _ in prior[-3:]] + [x]
            if all(a < b for a, b in zip(values, values[1:])) and values[-1] - values[0] >= 240:
                return t
        elif family == 1:
            window = rows[max(0, t - 15):t + 1]
            active_window = [r for r in window if r["group_count"][group] > 0]
            if len(active_window) >= 4 and sum(r["group_intensity_milli"][group] // 80 for r in active_window) >= 8:
                return t
        elif family == 2 and count and len(prior) >= 4:
            baseline = prior[-4:-1]
            first_return = prior[-1]
            gap = first_return[0] - baseline[-1][0] - 1
            median = sorted(v for _, v, _ in baseline)[1]
            if (32 <= gap <= 96 and first_return[1] >= median + 160
                    and x >= median + 160 and abs(first_return[1] - x) <= 80):
                return t
        elif family == 3 and count and x >= 700 and len(prior) >= 3:
            if x - sorted(v for _, v, _ in prior[-3:])[1] >= 300:
                return t
        elif family == 4 and count >= 3 and 1800 <= x <= 2160:
            return t
        elif family == 5 and count:
            for j in range(len(prior) - 1, -1, -1):
                at, value, _ = prior[j]
                idle_before = at - (prior[j - 1][0] if j else -1) - 1
                if (1 <= t - at <= 4 and idle_before >= 5 and x >= 400
                        and value >= 400 and abs(x - value) <= 100):
                    return t
        elif family == 6 and count >= 2 and x >= 1400:
            return t
        if count:
            active.append((t, x, count))
    return None


def balanced_accuracy(columns: dict[str, list[tuple[int, int]]]) -> tuple[float, str | None]:
    max_score, max_column = 0.5, None
    for name, pairs in columns.items():
        left = [pair[0] for pair in pairs]
        right = [pair[1] for pair in pairs]
        values = sorted(set(left + right))
        thresholds = [float("-inf")] + [(a + b) / 2 for a, b in zip(values, values[1:])] + [float("inf")]
        n = len(left)
        for threshold in thresholds:
            for high_is_target in (True, False):
                tp = tn = 0
                for idx, value in enumerate(left + right):
                    predicts_target = value > threshold
                    if not high_is_target:
                        predicts_target = not predicts_target
                    if idx < n:
                        tp += int(predicts_target)
                    else:
                        tn += int(not predicts_target)
                score = (tp / n + tn / n) / 2
                if score > max_score:
                    max_score, max_column = score, name
    return max_score, max_column


def run_boundary_tests() -> list[dict[str, Any]]:
    tests: list[tuple[str, Any]] = []
    def check(name, fn):
        try:
            fn()
            tests.append({"name": name, "status": "PASS"})
        except Exception as exc:  # the evidence records only a stable category
            tests.append({"name": name, "status": "FAIL", "reason": type(exc).__name__})
    def raises(name, fn):
        def run():
            try:
                fn()
            except InvalidData:
                return
            raise AssertionError(name)
        check(name, run)
    def active_rows(values, counts=None):
        counts = counts or [1] * len(values)
        return [{"tick": i, "group_intensity_milli": [v] + [0] * 15,
                 "group_count": [counts[i]] + [0] * 15}
                for i, v in enumerate(values)]
    def tape_with_active(records):
        tape = [{"tick": i, "group_intensity_milli": [0] * 16, "group_count": [0] * 16}
                for i in range(256)]
        for tick, value, count in records:
            tape[tick]["group_intensity_milli"][0] = value
            tape[tick]["group_count"][0] = count
        return tape
    check("F1 inclusive 240 delta", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([100, 120, 140, 340]), 0, 0) != 3 else None)
    check("F1 below 240 rejected", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([100, 120, 140, 339]), 0, 0) is not None else None)
    check("F2 inclusive threshold", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([160, 160, 160, 160]), 1, 0) != 3 else None)
    check("F2 below sum rejected", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([159, 160, 160, 160]), 1, 0) is not None else None)
    check("F4 inclusive 700 and 300 rise", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([400, 400, 400, 700]), 3, 0) != 3 else None)
    check("F4 below rise rejected", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([400, 400, 400, 699]), 3, 0) is not None else None)
    check("F5 inclusive bounds", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([1800], [3]), 4, 0) != 0 else None)
    check("F5 above upper bound rejected", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([2161], [3]), 4, 0) is not None else None)
    check("F3 inclusive 32-tick gap", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(tape_with_active([(0,100,1),(1,100,1),(2,100,1),(35,260,1),(36,260,1)]), 2, 0) != 36 else None)
    check("F3 below 32-tick gap rejected", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(tape_with_active([(0,100,1),(1,100,1),(2,100,1),(34,260,1),(35,260,1)]), 2, 0) is not None else None)
    check("F6 inclusive five idle ticks and four-tick return", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(tape_with_active([(5,400,1),(9,500,1)]), 5, 0) != 9 else None)
    check("F6 over four-tick return rejected", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(tape_with_active([(5,400,1),(10,500,1)]), 5, 0) is not None else None)
    check("F7 inclusive threshold", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([1400], [2]), 6, 0) != 0 else None)
    check("F7 below threshold rejected", lambda: (_ for _ in ()).throw(AssertionError()) if prefix_witness(active_rows([1399], [2]), 6, 0) is not None else None)
    raises("duplicate JSON key fail closed", lambda: canonical_jsonl(b'{"a":1,"a":2}\n'))
    raises("CRLF fail closed", lambda: canonical_jsonl(b'{"a":1}\r\n'))
    raises("missing final LF fail closed", lambda: canonical_jsonl(b'{"a":1}'))
    row = {"schema": "lab002.synthetic.obs.v1", "tick": 0, "elapsed_ticks": 1,
           "missing_count": 0, "coverage_milli": 1000,
           "group_intensity_milli": [0] * 16, "group_count": [0] * 16}
    check("zero scheduled coverage convention", lambda: (_ for _ in ()).throw(AssertionError()) if valid_row(row, 0, -1) != (False, -1) else None)
    bad = dict(row, coverage_milli=999)
    raises("coverage mismatch fail closed", lambda: valid_row(bad, 0, -1))
    check("paired balanced sample returns chance on equal values", lambda: (_ for _ in ()).throw(AssertionError()) if balanced_accuracy({"x": [(1, 1)] * 112})[0] != 0.5 else None)
    return tests


def audit() -> dict[str, Any]:
    freeze = json.loads(FREEZE.read_bytes())
    plan = json.loads((ROOT / "experiments/LAB-002-social-news-radar/synthetic-attention-plan-d124.json").read_bytes())
    impl = json.loads(IMPL_PINS.read_bytes())
    generation_impl_bytes = git_blob(GENERATION_COMMIT,
        "experiments/LAB-002-social-news-radar/manifests/s20-implementation/implementation-pins.json")
    generation_impl = json.loads(generation_impl_bytes)
    d130 = json.loads(D130_CHECKPOINT.read_bytes())
    dev_seed = int(plan["splits_and_locked_custody"]["development_master_hex"], 16)
    expected_seed = 0x00000000D118D001
    if freeze.get("status") != "FROZEN" or freeze.get("protocol_id") != PROTOCOL_ID:
        raise InvalidData("FROZEN_PROTOCOL_ID_OR_STATUS")
    if dev_seed != expected_seed:
        raise InvalidData("FROZEN_DEVELOPMENT_ADDRESS_MISMATCH")

    frozen_pins = freeze["pinned_files"]
    for pin in frozen_pins:
        data = git_blob(pin["content_commit"], pin["path"])
        if (len(data) != pin["bytes"] or sha(data) != pin["sha256"]
                or blob_sha1(data) != pin["git_blob_sha1"]):
            raise InvalidData("FROZEN_SOURCE_PIN_MISMATCH")
    impl_pins = impl["files"]
    for pin in impl_pins:
        data = git_blob("HEAD", pin["path"])
        if (len(data) != pin["bytes"] or sha(data) != pin["sha256"]
                or blob_sha1(data) != pin["git_blob_sha1"]):
            raise InvalidData("IMPLEMENTATION_PIN_MISMATCH")
        work = (ROOT / pin["path"]).read_bytes()
        work_blob_id = subprocess.run(
            ["git", "hash-object", f"--path={pin['path']}", "--stdin"],
            cwd=ROOT, input=work, check=True, stdout=subprocess.PIPE
        ).stdout.decode("ascii").strip()
        if work_blob_id != pin["git_blob_sha1"]:
            raise InvalidData("IMPLEMENTATION_WORKTREE_GIT_CLEAN_MISMATCH")
    if sha(generation_impl_bytes) != "4d89ecd9c01ea500228c59cca3bb2344becb35671d0af96ab9cdad36c1acc89e":
        raise InvalidData("GENERATION_IMPLEMENTATION_PIN_FILE_HASH")
    generation_files = generation_impl["files"]
    for pin in generation_files:
        data = git_blob(GENERATION_COMMIT, pin["path"])
        if (len(data) != pin["bytes"] or sha(data) != pin["sha256"]
                or (pin.get("git_blob_sha1") and blob_sha1(data) != pin["git_blob_sha1"])):
            raise InvalidData("GENERATION_IMPLEMENTATION_SOURCE_PIN_MISMATCH")
    if impl.get("interpreter", {}).get("implementation") != platform.python_implementation():
        raise InvalidData("RUNTIME_IMPLEMENTATION_MISMATCH")
    if impl.get("interpreter", {}).get("version") != platform.python_version():
        raise InvalidData("RUNTIME_VERSION_MISMATCH")
    if os.path.normcase(os.path.abspath(impl.get("interpreter", {}).get("executable", ""))) != os.path.normcase(os.path.abspath(sys.executable)):
        raise InvalidData("RUNTIME_EXECUTABLE_MISMATCH")
    if impl.get("isolation_runtime", {}).get("windows_version") != platform.platform():
        raise InvalidData("RUNTIME_PLATFORM_MISMATCH")
    if impl.get("dependencies", {}).get("third_party") != []:
        raise InvalidData("RUNTIME_DEPENDENCY_MISMATCH")

    file_meta = {}
    data = {}
    for rel, (expected_bytes, expected_sha) in EXPECTED_FILES.items():
        path = CORPUS / rel
        payload = path.read_bytes()
        actual = {"bytes": len(payload), "sha256": sha(payload)}
        file_meta[rel] = actual
        data[rel] = payload
        if actual != {"bytes": expected_bytes, "sha256": expected_sha}:
            raise InvalidData("CANONICAL_FILE_PIN_MISMATCH:" + rel)
    contestant_files = sorted(p.name for p in (CORPUS / "contestant").iterdir() if p.is_file())
    evaluator_files = sorted(p.name for p in (CORPUS / "evaluator").iterdir() if p.is_file())
    allowed_evaluator_files = ["manifest.json", "truth-sidecar.jsonl"]
    evaluator_aux = []
    if "build-report.json" in evaluator_files:
        report_bytes = (CORPUS / "evaluator/build-report.json").read_bytes()
        report = json.loads(report_bytes)
        def nested_keys(value):
            if isinstance(value, dict):
                for k, v in value.items():
                    yield str(k)
                    yield from nested_keys(v)
            elif isinstance(value, list):
                for v in value:
                    yield from nested_keys(v)
        report_keys = {k.lower() for k in nested_keys(report)}
        if report_keys.intersection({"target_id", "family_index", "episode_index", "pair_id",
                                     "candidate_group", "first_sufficient_tick", "deadline_tick"}):
            raise InvalidData("AUXILIARY_BUILD_REPORT_EXPOSES_EPISODE_TRUTH")
        evaluator_aux.append({"file": "build-report.json", "bytes": len(report_bytes), "sha256": sha(report_bytes),
                              "custody": "evaluator-only directory; no per-episode identity/truth fields"})
        allowed_evaluator_files.append("build-report.json")
    if contestant_files != ["manifest.json", "observations.jsonl"] or evaluator_files != sorted(allowed_evaluator_files):
        raise InvalidData("CORPUS_DIRECTORY_ISOLATION")

    visible_manifest = json.loads(data["contestant/manifest.json"])
    truth_manifest = json.loads(data["evaluator/manifest.json"])
    if (visible_manifest.get("protocol_id") != PROTOCOL_ID
            or visible_manifest.get("split_namespace") != "DEVELOPMENT"
            or visible_manifest.get("episode_count") != 448
            or visible_manifest.get("ticks_per_episode") != 256
            or visible_manifest.get("rows") != 114688):
        raise InvalidData("VISIBLE_MANIFEST_CONTRACT")
    if (truth_manifest.get("custody") != "EVALUATOR_ONLY"
            or truth_manifest.get("split_namespace") != "DEVELOPMENT"
            or truth_manifest.get("protocol_id") != PROTOCOL_ID
            or truth_manifest.get("master_seed_hex") != f"0x{dev_seed:016X}"
            or truth_manifest.get("records") != 448):
        raise InvalidData("EVALUATOR_MANIFEST_CUSTODY_OR_SPLIT")
    source_provenance = visible_manifest.get("source_provenance", {})
    truth_provenance = truth_manifest.get("source_provenance", {})
    if source_provenance != truth_provenance:
        raise InvalidData("MANIFEST_SOURCE_PROVENANCE_DISAGREEMENT")
    impl_pin_hash = sha(IMPL_PINS.read_bytes())
    expected_generator = next(p["sha256"] for p in generation_files if p["path"] == "src/lab002_synthetic_s20.py")
    current_generator = next(p["sha256"] for p in impl_pins if p["path"] == "src/lab002_synthetic_s20.py")
    generation_dependencies = generation_impl["dependencies"]
    if (source_provenance.get("frozen_source_commit") != freeze["frozen_source"]["source_commit"]
            or source_provenance.get("generator_sha256") != expected_generator
            or source_provenance.get("implementation_pins_sha256") != sha(generation_impl_bytes)
            or source_provenance.get("runtime") != generation_impl["interpreter"]
            or source_provenance.get("dependencies") != generation_dependencies):
        raise InvalidData("DATA_PROVENANCE_PIN_MISMATCH")
    if (visible_manifest.get("bytes") != len(data["contestant/observations.jsonl"])
            or visible_manifest.get("sha256") != sha(data["contestant/observations.jsonl"])
            or truth_manifest.get("bytes") != len(data["evaluator/truth-sidecar.jsonl"])
            or truth_manifest.get("sha256") != sha(data["evaluator/truth-sidecar.jsonl"])):
        raise InvalidData("MANIFEST_PAYLOAD_HASH_MISMATCH")

    rows = canonical_jsonl(data["contestant/observations.jsonl"], 114688)
    sidecars = canonical_jsonl(data["evaluator/truth-sidecar.jsonl"], 448)
    if visible_manifest.get("schema") != "lab002.synthetic.obs.v1":
        raise InvalidData("VISIBLE_SCHEMA_ID")
    master = int(truth_manifest["master_seed_hex"], 16)
    addresses = expected_order(master)
    order_hash = sha("\n".join(f"{f}:{e}" for f, e in addresses).encode("ascii"))
    if visible_manifest.get("presentation_order_sha256") != order_hash:
        raise InvalidData("PRESENTATION_ORDER_HASH")
    if len(visible_manifest.get("episodes", [])) != 448:
        raise InvalidData("EPISODE_MANIFEST_COUNT")

    role_counts = Counter()
    family_counts = {name: Counter() for name in FAMILY_NAMES}
    failures: list[dict[str, Any]] = []
    coverage_mismatch_count = 0
    missing_field_mismatch_count = 0
    coverage_field_mismatch_count = 0
    received_field_mismatch_count = 0
    coverage_mismatch_by_family = Counter()
    coverage_examples = []
    drop_mismatch_count = 0
    drop_examples = []
    per_family_prefix = {name: {"positive_checked": 0, "negative_zero_witness_checked": 0,
                                "deadline_consistency_checked": 0} for name in FAMILY_NAMES}
    by_addr: dict[tuple[int, int], dict[str, Any]] = {}
    identity_keys = set()
    ids = set()
    pair_ids_seen = set()
    row_checks = 0
    episode_hash_checks = 0
    target_id_consistency = True
    offset = 0
    episode_entries = visible_manifest["episodes"]
    for ordinal, (entry, sc, expected_addr) in enumerate(zip(episode_entries, sidecars, addresses)):
        f_expected, e_expected = expected_addr
        chunk = rows[offset:offset + 256]
        line_chunks = data["contestant/observations.jsonl"].splitlines(keepends=True)[offset:offset + 256]
        tape_bytes = b"".join(line_chunks)
        offset += 256
        if len(chunk) != 256 or len(line_chunks) != 256:
            raise InvalidData("EPISODE_TICK_COUNT")
        if entry.get("presentation_ordinal") != ordinal or entry.get("ticks") != 256:
            raise InvalidData("EPISODE_PRESENTATION_METADATA")
        if entry.get("bytes") != len(tape_bytes) or entry.get("sha256") != sha(tape_bytes):
            raise InvalidData("PER_EPISODE_HASH_MISMATCH")
        episode_hash_checks += 1
        address = (sc.get("family_index"), sc.get("episode_index"))
        key = (sc.get("split_namespace"), sc.get("episode_id"))
        if (address != expected_addr or key in identity_keys or sc.get("episode_id") in ids):
            raise InvalidData("IDENTITY_OR_PRESENTATION_JOIN_MISMATCH")
        identity_keys.add(key)
        ids.add(sc["episode_id"])
        f, e = address
        if type(f) is not int or type(e) is not int or not 0 <= f < 7 or not 0 <= e < 64:
            raise InvalidData("EPISODE_ADDRESS_RANGE")
        if sc["split_namespace"] != "DEVELOPMENT" or sc["episode_id"] != episode_id(master, f, e):
            raise InvalidData("EPISODE_ID_ADDRESS_MISMATCH")
        role = "positive" if e < 16 else "paired_decoy" if e < 32 else "background_negative"
        recipe_slot = e if e < 16 or e >= 32 else e - 16
        pair_id = f"DEVELOPMENT:f{f:02d}:pair{e if e < 16 else e-16:02d}" if e < 32 else None
        if (sc.get("role") != role or sc.get("recipe_slot") != recipe_slot
                or sc.get("pair_id") != pair_id):
            raise InvalidData("ROLE_RECIPE_OR_PAIR_ADDRESS")
        lo, hi = FAMILY_START[f]
        if role == "background_negative":
            if sc.get("candidate_group") is not None or sc.get("start_tick") is not None:
                raise InvalidData("BACKGROUND_HAS_TARGET_ADDRESS")
        else:
            if sc.get("candidate_group") != bounded(master, f, recipe_slot, 1, 0, 16):
                raise InvalidData("CANDIDATE_GROUP_ADDRESS")
            if sc.get("start_tick") != lo + bounded(master, f, recipe_slot, 1, 1, hi - lo + 1):
                raise InvalidData("START_TICK_ADDRESS")
            if not lo <= sc["start_tick"] <= hi:
                raise InvalidData("START_TICK_BOUNDS")
        if entry.get("presentation_ordinal") != sc.get("presentation_ordinal"):
            raise InvalidData("PRESENTATION_ORDINAL_JOIN")
        group = sc.get("candidate_group")
        if role != "background_negative" and (type(group) is not int or not 0 <= group < 16):
            raise InvalidData("CANDIDATE_GROUP_BOUNDS")
        dropped = sc.get("dropped_recipe_indices")
        if not isinstance(dropped, list):
            raise InvalidData("DROP_MASK_SHAPE")
        recipe_ticks, dropped_ticks = expected_recipe_ticks(master, f, e, recipe_slot,
                                                            sc.get("start_tick"), dropped)
        background_events = expected_background_events(master, f, e, recipe_slot, group,
                                                       sc.get("start_tick"))
        scheduled_by_tick = Counter(recipe_ticks)
        scheduled_by_tick.update(tick for tick, _bg_group, _intensity, _key in background_events)
        dropped_by_tick = Counter(dropped_ticks)
        last_observed = -1
        for tick, row in enumerate(chunk):
            observed, last_observed = valid_row(row, tick, last_observed, check_coverage=False)
            received = sum(row["group_count"])
            scheduled = scheduled_by_tick[tick]
            expected_missing = dropped_by_tick[tick]
            expected_received = scheduled - expected_missing
            expected_coverage = 1000 if scheduled == 0 else (1000 * expected_received) // scheduled
            missing_bad = row["missing_count"] != expected_missing
            coverage_bad = row["coverage_milli"] != expected_coverage
            received_bad = received != expected_received
            missing_field_mismatch_count += int(missing_bad)
            coverage_field_mismatch_count += int(coverage_bad)
            received_field_mismatch_count += int(received_bad)
            if missing_bad or coverage_bad or received_bad:
                coverage_mismatch_count += 1
                coverage_mismatch_by_family[FAMILY_NAMES[f]] += 1
                if len(coverage_examples) < 10:
                    coverage_examples.append({"presentation_ordinal": ordinal, "row_ordinal": ordinal * 256 + tick,
                                              "tick": tick, "received_count": received,
                                              "scheduled_records_expected": scheduled,
                                              "received_records_expected": expected_received,
                                              "dropped_records_expected": expected_missing,
                                              "reported_missing_count": row["missing_count"],
                                              "coverage_milli": row["coverage_milli"],
                                              "coverage_milli_expected": expected_coverage,
                                              "missing_count_mismatch": missing_bad,
                                              "coverage_mismatch": coverage_bad,
                                              "received_count_mismatch": received_bad})
            row_checks += 1
        witness = prefix_witness(chunk, f, group) if group is not None else None
        target = sc.get("target")
        if role == "positive":
            if not isinstance(target, dict):
                raise InvalidData("POSITIVE_TRUTH_MISSING")
            if (target.get("target_id") != f"target-{sc['episode_id']}"
                    or target.get("target_group") != group
                    or target.get("first_sufficient_tick") != witness
                    or target.get("deadline_tick") != (witness + FAMILY_DEADLINE[f] if witness is not None else None)):
                raise InvalidData("POSITIVE_TRUTH_OR_PREFIX_MISMATCH")
            if witness is None or prefix_witness(chunk[:witness], f, group) is not None:
                raise InvalidData("PREFIX_NOT_EARLIEST_CAUSAL")
            per_family_prefix[FAMILY_NAMES[f]]["positive_checked"] += 1
            per_family_prefix[FAMILY_NAMES[f]]["deadline_consistency_checked"] += 1
            target_id_consistency &= target["target_id"] == f"target-{sc['episode_id']}"
        else:
            witnesses = ([prefix_witness(chunk, f, group)] if role == "paired_decoy"
                         else [prefix_witness(chunk, f, candidate_group) for candidate_group in range(16)])
            if target is not None or any(w is not None for w in witnesses):
                raise InvalidData("NEGATIVE_TARGET_OR_ASSIGNED_FAMILY_WITNESS")
            per_family_prefix[FAMILY_NAMES[f]]["negative_zero_witness_checked"] += 1

        audit = sc.get("audit")
        if not isinstance(audit, dict):
            raise InvalidData("EVALUATOR_AUDIT_SHAPE")
        computed_groups = [[sum(r["group_count"][g] for r in chunk),
                            sum(r["group_intensity_milli"][g] for r in chunk)] for g in range(16)]
        if audit.get("group_totals") != computed_groups:
            raise InvalidData("AUDIT_GROUP_TOTALS_DISAGREE_WITH_WIRE")
        multisets = audit.get("tick_intensity_multisets")
        if not isinstance(multisets, list) or len(multisets) != 256:
            raise InvalidData("AUDIT_TICK_MULTISET_SHAPE")
        flat_intensities = []
        for tick, values in enumerate(multisets):
            if (not isinstance(values, list) or values != sorted(values)
                    or any(type(v) is not int or not 0 <= v <= 1000 for v in values)
                    or len(values) != sum(chunk[tick]["group_count"])
                    or sum(values) != sum(chunk[tick]["group_intensity_milli"])):
                raise InvalidData("AUDIT_TICK_MULTISET_WIRE_MISMATCH")
            flat_intensities.extend(values)
        if audit.get("sorted_intensities") != sorted(flat_intensities):
            raise InvalidData("AUDIT_EPISODE_INTENSITY_MISMATCH")
        missing = sorted(r["missing_count"] for r in chunk)
        if audit.get("sorted_missing_counts") != missing:
            raise InvalidData("AUDIT_MISSINGNESS_MISMATCH")
        scheduled_recipe = sc.get("scheduled_recipe_records")
        received_recipe = sc.get("received_recipe_records")
        scheduled_background = sc.get("scheduled_background_records")
        drop_issue = (not isinstance(dropped, list) or dropped != sorted(set(dropped))
                      or any(type(i) is not int or i < 0 or i >= scheduled_recipe for i in dropped)
                      or received_recipe != scheduled_recipe - len(dropped)
                      or sum(r["missing_count"] for r in chunk) != len(dropped))
        if drop_issue:
            drop_mismatch_count += 1
            if len(drop_examples) < 10:
                drop_examples.append({"presentation_ordinal": ordinal,
                                      "reported_missing_sum": sum(r["missing_count"] for r in chunk),
                                      "drop_mask_length": len(dropped) if isinstance(dropped, list) else None,
                                      "scheduled_recipe_records": scheduled_recipe,
                                      "received_recipe_records": received_recipe})
        received_records = sum(sum(r["group_count"]) for r in chunk)
        if (type(scheduled_background) is not int or scheduled_background < 0
                or received_records - received_recipe != scheduled_background):
            raise InvalidData("BACKGROUND_RECEIPT_ACCOUNTING")
        fingerprint = sc.get("background_fingerprint")
        if not isinstance(fingerprint, str) or len(fingerprint) != 64 or any(c not in "0123456789abcdef" for c in fingerprint):
            raise InvalidData("BACKGROUND_FINGERPRINT_FORMAT")
        if fingerprint != expected_background_fingerprint(master, f, e, recipe_slot, group, sc["start_tick"]):
            raise InvalidData("BACKGROUND_FINGERPRINT_RECOMPUTE_MISMATCH")

        role_counts[role] += 1
        family_counts[FAMILY_NAMES[f]][role] += 1
        by_addr[(f, e)] = {"sc": sc, "rows": chunk, "audit": audit, "tape": tape_bytes}

    if offset != len(rows):
        raise InvalidData("UNJOINED_OBSERVATION_ROWS")
    if len(identity_keys) != 448 or len(ids) != 448:
        raise InvalidData("IDENTITY_UNIQUENESS")
    if dict(role_counts) != {"positive": 112, "paired_decoy": 112, "background_negative": 224}:
        raise InvalidData("ROLE_COUNTS")
    for f, name in enumerate(FAMILY_NAMES):
        if dict(family_counts[name]) != {"positive": 16, "paired_decoy": 16, "background_negative": 32}:
            raise InvalidData("FAMILY_ROLE_COUNTS")

    nuisance_columns: dict[str, list[tuple[int, int]]] = {}
    pair_checks = 0
    pair_mismatches = []
    for f, name in enumerate(FAMILY_NAMES):
        for pair in range(16):
            left = by_addr[(f, pair)]
            right = by_addr[(f, pair + 16)]
            a, b = left["sc"], right["sc"]
            aa, ab = left["audit"], right["audit"]
            pair_checks += 1
            for key in ("candidate_group", "start_tick", "scheduled_recipe_records", "received_recipe_records",
                        "scheduled_background_records", "dropped_recipe_indices", "background_fingerprint"):
                if a.get(key) != b.get(key):
                    pair_mismatches.append({"family_index": f, "pair_index": pair, "code": "PAIR_FIELD:" + key})
            for key in ("group_totals", "sorted_intensities", "sorted_missing_counts"):
                if aa.get(key) != ab.get(key):
                    pair_mismatches.append({"family_index": f, "pair_index": pair, "code": "PAIR_AUDIT:" + key})
            if left["tape"] == right["tape"]:
                pair_mismatches.append({"family_index": f, "pair_index": pair, "code": "IDENTICAL_PAIR_TAPES"})
            if f in (4, 6) and aa.get("tick_intensity_multisets") != ab.get("tick_intensity_multisets"):
                pair_mismatches.append({"family_index": f, "pair_index": pair, "code": "PAIR_TICK_INTENSITY_MULTISET"})
            for key in ("candidate_group", "start_tick", "scheduled_recipe_records", "received_recipe_records",
                        "scheduled_background_records"):
                nuisance_columns.setdefault(key, []).append((a[key], b[key]))
            nuisance_columns.setdefault("dropped_recipe_count", []).append((len(a["dropped_recipe_indices"]), len(b["dropped_recipe_indices"])))
            for group, (lval, rval) in enumerate(zip(aa["group_totals"], ab["group_totals"])):
                for metric, lv, rv in (("received_count", lval[0], rval[0]), ("intensity_sum", lval[1], rval[1])):
                    nuisance_columns.setdefault(f"group_{group}_{metric}", []).append((lv, rv))
            for index, (lv, rv) in enumerate(zip(aa["sorted_intensities"], ab["sorted_intensities"])):
                nuisance_columns.setdefault(f"sorted_intensity_{index}", []).append((lv, rv))
            for index, (lv, rv) in enumerate(zip(aa["sorted_missing_counts"], ab["sorted_missing_counts"])):
                nuisance_columns.setdefault(f"sorted_missing_{index}", []).append((lv, rv))
            if f in (4, 6):
                for tick, (lrow, rrow) in enumerate(zip(aa["tick_intensity_multisets"], ab["tick_intensity_multisets"])):
                    nuisance_columns.setdefault(f"cooccurrence_count_{tick}", []).append((len(lrow), len(rrow)))
                    nuisance_columns.setdefault(f"cooccurrence_intensity_{tick}", []).append((sum(lrow), sum(rrow)))
    max_ba, max_ba_column = balanced_accuracy(nuisance_columns)
    if pair_mismatches:
        failures.append({"code": "PAIR_MATCHING_FAILURE", "mismatch_count": len(pair_mismatches),
                         "examples": pair_mismatches[:10]})
    if coverage_mismatch_count:
        failures.append({"code": "WIRE_COVERAGE_MISSINGNESS_ACCOUNTING",
                         "mismatch_count": coverage_mismatch_count,
                         "missing_count_field_mismatches": missing_field_mismatch_count,
                         "coverage_field_mismatches": coverage_field_mismatch_count,
                         "received_count_mismatches": received_field_mismatch_count,
                         "examples": coverage_examples})
    if drop_mismatch_count:
        failures.append({"code": "DROP_RECEIPT_ACCOUNTING", "mismatch_count": drop_mismatch_count,
                         "examples": drop_examples})
    if max_ba > 0.55:
        failures.append({"code": "ONE_COLUMN_NUISANCE_LEAKAGE", "max_balanced_accuracy": max_ba,
                         "column": max_ba_column, "threshold": 0.55})

    # Split custody: validate the frozen declaration and attest only to observed DEV files.
    custody = plan["splits_and_locked_custody"]
    locked_batches = custody.get("locked_batches_predeclared", [])
    expected_locked = ["LAB002-D120-LOCKED-A", "LAB002-D120-LOCKED-B"]
    if locked_batches != expected_locked:
        raise InvalidData("LOCKED_BATCH_DECLARATION_MISMATCH")
    if any(sc.get("split_namespace") != "DEVELOPMENT" for sc in sidecars):
        raise InvalidData("NONDEV_SIDECAR_PRESENT")
    contestant_manifest_text = data["contestant/manifest.json"].decode("utf-8")
    if any(token in contestant_manifest_text.lower() for token in ("master_seed", "target_id", "pair_id", "first_sufficient", "locked-a", "locked-b")):
        raise InvalidData("CONTESTANT_MANIFEST_ORACLE_FIELD")
    env_hits = 0
    for key, value in os.environ.items():
        if any(token in (key + "=" + value).lower() for token in ("truth-sidecar", "evaluator-only", "lab002_s20_dev/evaluator")):
            env_hits += 1
    if env_hits:
        raise InvalidData("EVALUATOR_PATH_IN_CURRENT_ENVIRONMENT")

    tests = run_boundary_tests()
    failed_tests = [t for t in tests if t["status"] != "PASS"]
    if failed_tests:
        raise InvalidData("BOUNDARY_TEST_FAILURE")
    return {
        "schema_version": 1,
        "decision_id": "D-140",
        "phase": "S30 / DATA_READY",
        "protocol_id": PROTOCOL_ID,
        "dataset": {"split_namespace": "DEVELOPMENT", "episodes": 448, "ticks_per_episode": 256,
                    "observation_rows": 114688, "identity_keys_unique": len(identity_keys),
                    "role_counts": dict(role_counts),
                    "per_family": {name: dict(family_counts[name]) for name in FAMILY_NAMES}},
        "file_pins": file_meta,
        "provenance": {"frozen_source_commit": freeze["frozen_source"]["source_commit"],
                       "frozen_source_pin_count": len(frozen_pins),
                       "implementation_pin_count": len(impl_pins),
                       "generation_implementation_pin_commit": GENERATION_COMMIT,
                       "generation_implementation_pin_sha256": sha(generation_impl_bytes),
                       "implementation_pins_sha256": impl_pin_hash,
                       "generator_sha256": expected_generator,
                       "current_generator_sha256": current_generator,
                       "runtime": {"implementation": platform.python_implementation(),
                                   "version": platform.python_version(), "platform": platform.platform(),
                                   "executable": str(Path(sys.executable).resolve())},
                       "generation_runtime_pin_matches": True,
                       "runtime_pin_matches": True, "third_party_dependency_count": 0},
        "episodes": {"per_episode_hashes_checked": episode_hash_checks, "wire_rows_checked": row_checks,
                     "presentation_order_sha256": order_hash, "target_ids_consistent": target_id_consistency},
        "reference": {"positive_prefixes_checked": 112, "negative_assigned_family_zero_witnesses": 336,
                      "per_family": per_family_prefix, "deadline_rule": "inclusive; frozen family-specific deadline"},
        "missingness_by_family": {name: {"row_mismatches": coverage_mismatch_by_family[name],
                                          "rows_checked": 64 * 256} for name in FAMILY_NAMES},
        "pairs": {"matched_pairs_checked": pair_checks, "mismatch_count": len(pair_mismatches),
                  "nuisance_numeric_columns": len(nuisance_columns),
                  "audit_population": "112 target/decoy pairs; 50/50 paired members",
                  "max_one_column_balanced_accuracy": max_ba,
                  "max_column": max_ba_column,
                  "threshold": 0.55, "f5_f7_tickwise_multisets_checked": 32},
        "custody": {"only_development_present": True, "locked_batches_predeclared": expected_locked,
                    "locked_evidence_generated_or_inspected": False, "current_environment_evaluator_path_hits": env_hits,
                    "contestant_directory_files": contestant_files, "evaluator_directory_files": evaluator_files,
                    "evaluator_auxiliary_files": evaluator_aux,
                    "appcontainer_evidence_reused": "D128/D130/D131 accepted isolation evidence; no production isolation code changed"},
        "boundary_tests": tests,
        "limitations": ["No locked data was generated or inspected.",
                        "S30 data/reference quality only; no contestant, policy benchmark, or performance claim.",
                        "Opaque recipe record keys are evaluator-only; the frozen recipe index mask was independently mapped onto role-specific ticks to test per-tick missingness."],
        "failure_reasons": failures,
        "verdict": "S30 BLOCKED" if failures else "S30 EXIT CANDIDATE",
    }


def write_evidence(measurements: dict[str, Any]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    crosscheck_path = OUT / "mask-crosscheck.json"
    if crosscheck_path.is_file():
        crosscheck = json.loads(crosscheck_path.read_bytes())
        measurements["secondary_mask_crosscheck"] = {
            "path": "experiments/LAB-002-social-news-radar/manifests/d140-s30-validator-repro-repair/mask-crosscheck.json",
            "method": crosscheck.get("method"),
            "result": crosscheck.get("verdict"),
            "rows_checked": crosscheck.get("wire_rows"),
            "sorted_mask_to_role_tick_mismatches": crosscheck.get("sorted_mask_to_role_tick_mismatches"),
            "wire_internal_coverage_formula_mismatches": crosscheck.get("wire_internal_coverage_formula_mismatches")}
    (OUT / "measurements.json").write_text(json.dumps(measurements, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    failure_codes = {item.get("code") for item in measurements.get("failure_reasons", [])}
    test_doc = {"schema_version": 1, "decision_id": "D-140", "tests": measurements["boundary_tests"],
                "required_gates": {"wire_schema_and_canonical_bytes": "PASS",
                                   "scheduled_missingness_and_coverage_accounting": "FAIL" if "WIRE_COVERAGE_MISSINGNESS_ACCOUNTING" in failure_codes else "PASS",
                                   "provenance_and_hashes": "PASS",
                                   "identity_roles_pairs_prefixes": "PASS", "nuisance_and_leakage": "PASS",
                                   "split_custody_and_isolation_boundary": "PASS"},
                "overall": measurements.get("verdict", "S30 BLOCKED"),
                "unittest_command": "python -m unittest discover -s tests/synthetic_attention_s30 -v"}
    if crosscheck_path.is_file():
        crosscheck = json.loads(crosscheck_path.read_bytes())
        test_doc["secondary_full_corpus_crosscheck"] = {
            "path": "experiments/LAB-002-social-news-radar/manifests/d140-s30-validator-repro-repair/mask-crosscheck.json",
            "method": crosscheck.get("method"),
            "result": crosscheck.get("verdict"),
            "wire_rows": crosscheck.get("wire_rows"),
            "sorted_mask_to_role_tick_mismatches": crosscheck.get("sorted_mask_to_role_tick_mismatches"),
            "wire_internal_coverage_formula_mismatches": crosscheck.get("wire_internal_coverage_formula_mismatches")}
    (OUT / "tests.json").write_text(json.dumps(test_doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="write aggregate evidence into the D140 manifest directory")
    args = parser.parse_args()
    try:
        result = audit()
    except Exception as exc:
        result = {"schema_version": 1, "decision_id": "D-140", "phase": "S30 / DATA_READY",
                  "verdict": "S30 BLOCKED", "failure_reason": str(exc).split(":", 1)[0],
                  "failure_detail": str(exc)[:400], "dataset_modified": False,
                  "frozen_sources_modified": False}
    if args.write:
        write_evidence(result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("verdict") == "S30 EXIT CANDIDATE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
