"""Independent S20 recipe/normalization oracle; imports no generator/encoder.

Checks raw construction, exact payloads, clocks, payload hashes, fixed registry,
jitter invariance and evidence seals. S30 label/stable-context adjudication is
explicitly pending. No contestant, threshold or benchmark is implemented here.
"""
from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def demand(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def random_integer(split: str, family: str, run: int, name: str, counter: int, m: int) -> int:
    key = "/".join(("A5-PCV1", split, family, str(run), name, str(counter)))
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:16], 16) % m


@lru_cache(maxsize=8192)
def oracle_q(raw: tuple[int, ...]) -> tuple[int, ...]:
    shifted = tuple(x - min(raw) for x in raw)
    denominator = sum(shifted)
    if not denominator:
        return (0,) * 24
    numerators = [x * 240_000_000 for x in shifted]
    floors = [n // denominator for n in numerators]
    # Sort the exact rational residuals, avoiding any floating arithmetic.
    ranked = sorted(range(24), key=lambda i: (-(numerators[i] - floors[i] * denominator), i))
    remaining = 240_000_000 - sum(floors)
    return tuple(floors[i] + (i in ranked[:remaining]) for i in range(24))


def oracle_rows(split: str, family: str, run: int, member: str):
    order = list(range(24))
    for end in reversed(range(1, 24)):
        index = random_integer(split, family, run, "perm", end, end + 1)
        order[end], order[index] = order[index], order[end]
    tau = 256 + random_integer(split, family, run, "tau", 0, 128)
    for k in range(1024):
        kind = "OBS"
        active = order[:6]
        values = {i: 1000 for i in active}
        in_probe = tau <= k < tau + 192
        if in_probe:
            if family == "F02":
                values = dict.fromkeys(order[6:12], 1000)
            elif family in ("F03", "F04"):
                values.update(dict.fromkeys(order[:3], 250 if family == "F03" else 2000))
            elif family == "F05":
                values = dict.fromkeys(active, 2000)
            elif family in ("F06", "F11"):
                values = dict.fromkeys(order[:5] + [order[6]], 1000)
            elif family == "F07":
                values = dict.fromkeys(order[:12], 1000)
            elif family == "F08":
                values = {i: 990 + 20 * random_integer(split, family, run, "noise", 24*k+i, 2) for i in active}
        if family == "F09" and tau <= k < tau + [1, 16, 64, 256][run % 4]:
            kind, values = "SILENCE", {}
        if family == "F10":
            if tau <= k < tau + 64:
                values = dict.fromkeys(order[6:12], 1000)
            elif tau + 64 <= k < tau + 128:
                values = dict.fromkeys(order[12:18], 1000)
            else:
                values = dict.fromkeys(active, 1000)
        if family == "F12":
            if k == tau:
                kind = "UNKNOWN"
            elif tau < k < tau + 65:
                values = dict.fromkeys(order[6:12], 1000)
            else:
                values = dict.fromkeys(active, 1000)
        if family == "F13":
            values = dict.fromkeys(range(24), 2000 if in_probe else 1000)
        raw = None if kind == "UNKNOWN" else tuple(values.get(i, 0) for i in range(24))
        q = None if raw is None else list(oracle_q(raw))
        event = {"v": 1, "k": k, "kind": kind, "q": q}
        line = (json.dumps(event, separators=(",", ":")) + "\n").encode("ascii")
        offset = 500_000 if member == "regular" else 100_000 + random_integer(split, family, run, "jitter", k, 800_001)
        time_us = 1_000_000 * k + offset
        evidence = {"k": k, "coverage_complete": kind != "UNKNOWN",
                    "aggregate_u": None if raw is None else list(raw),
                    "events": [{"u": list(raw), "event_time_us": time_us, "arrival_time_us": time_us}]
                    if kind == "OBS" else []}
        yield line, evidence, tau, order


def validate_dataset(root: Path, bundle: Path) -> dict:
    # Pin verification is orchestration, not reused recipe/normalization logic.
    from .dataset import implementation_pins, runtime, verify_protocol
    manifest_bytes = (bundle / "dataset-manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    demand(manifest_bytes == json_bytes(manifest), "noncanonical manifest")
    demand(manifest["protocol"] == verify_protocol(root), "protocol mismatch")
    demand(manifest["sources_config_schema"] == implementation_pins(root), "source/config/schema drift")
    demand(manifest["runtime"] == runtime(), "reference runtime drift")
    demand(manifest["state"] == "S20" and not any(manifest["claims"].values()), "invalid S20 claims")
    registry_bytes = (bundle / "split-registry.json").read_bytes()
    demand({"path": "split-registry.json", "bytes": len(registry_bytes), "sha256": digest(registry_bytes)} == manifest["registry"], "registry seal mismatch")
    registry = json.loads(registry_bytes)
    demand(registry_bytes == json_bytes(registry), "noncanonical registry")
    expected_keys = [(s, f"F{f:02}", r, m) for s, n in (("dev", 24), ("locked", 64))
                     for f in range(1, 14) for r in range(n)
                     for m in (("regular", "jitter") if f == 11 else ("regular",))]
    entries = registry["streams"]
    demand([(e["split"], e["family"], e["run"], e["member"]) for e in entries] == expected_keys, "split/member registry changed")
    demand(registry["primary_runs"] == {"dev": 312, "locked": 832} and registry["jitter_twins"] == {"dev": 24, "locked": 64}, "split counts changed")
    demand(registry["status"] == "FROZEN_S20" and registry["namespace"] == "A5-PCV1" and registry["protocol_id"] == "A5_PROTOCOL_V1", "registry edition changed")
    expected_paths = {"split-registry.json", "dataset-manifest.json"}
    payload_ticks, twins, representation_loss, material_onsets = 0, 0, 0, 0
    previous_f11 = None
    histories = {}
    for e in entries:
        split, family, run, member = e["split"], e["family"], e["run"], e["member"]
        name = f"{family}-{run}-{member}"
        paths = [f"{split}/contestant/{name}.jsonl", f"{split}/evaluator/{name}.raw.jsonl",
                 f"{split}/evaluator/{name}.ledger.json", f"{split}/evaluator/{name}.payload-sha256.txt"]
        demand(set(e["files"]) == set(paths), "unexpected artifact path")
        demand(e["quality_weight"] == (0 if member == "jitter" or family == "F13" else 1), "quality weighting changed")
        contents = []
        for relative in paths:
            path = (bundle / relative).resolve()
            demand(path.is_relative_to(bundle.resolve()), "path escape")
            data = path.read_bytes()
            demand(e["files"][relative] == {"bytes": len(data), "sha256": digest(data)}, f"artifact hash mismatch: {relative}")
            expected_paths.add(relative)
            contents.append(data)
        stream, raw_data, ledger_data, hashes = contents
        demand(b"\r" not in stream and not stream.startswith(b"\xef\xbb\xbf"), "wire newline/BOM")
        actual_lines, actual_raw = stream.splitlines(keepends=True), raw_data.splitlines(keepends=True)
        demand(len(actual_lines) == len(actual_raw) == 1024, "run not 1024 ticks")
        demand(hashes == b"".join((digest(line) + "\n").encode("ascii") for line in actual_lines), "per-payload hash mismatch")
        info = json.loads(ledger_data)
        demand(ledger_data == json_bytes(info), "noncanonical evaluator ledger")
        demand((info["split"], info["family"], info["run"], info["member"]) == (split, family, run, member), "ledger identity mismatch")
        demand(info["quality_weight"] == e["quality_weight"] and info["status"] == "S20_CONSTRUCTED_S30_LABEL_VALIDATION_PENDING", "ledger state/weight mismatch")
        history = hashlib.sha256()
        transition_map = {x["k"]: x for x in info["transitions"]}
        demand(len(transition_map) == len(info["transitions"]), "duplicate onset ledger")
        expected_transitions = []
        last_raw, last_event = None, None
        counts = {"OBS": 0, "SILENCE": 0, "UNKNOWN": 0}
        # History -> primary per-tick material/reappearance/unknown judgments.
        # Raw nuisance/loss flags never decide the primary judgment.
        targets = []
        tainted = False
        for k, (expected_line, expected_raw, tau, permutation) in enumerate(oracle_rows(split, family, run, member)):
            demand(actual_lines[k] == expected_line, f"recipe/wire mismatch: {name}/{k}")
            demand(actual_raw[k] == json_bytes(expected_raw), f"raw recipe mismatch: {name}/{k}")
            demand(info["tau"] == tau and info["permutation"] == permutation, "SHA draw mismatch")
            event = json.loads(expected_line)
            counts[event["kind"]] += 1
            tainted = tainted or event["kind"] == "UNKNOWN"
            history.update(expected_line)
            distance = None if last_event is None or last_event["q"] is None or event["q"] is None else sum(abs(x-y) for x, y in zip(last_event["q"], event["q"]))
            target = "U" if tainted else "R" if family == "F13" else "I" if k == 0 else "S" if event["kind"] == "SILENCE" else "G" if last_event["kind"] == "SILENCE" else "M" if distance is not None and distance >= 48_000_000 else "-"
            targets.append(target)
            if family == "F08":
                baseline = oracle_q(tuple(1000 if i in permutation[:6] else 0 for i in range(24)))
                demand(sum(abs(x-y) for x,y in zip(baseline, event["q"])) <= 6_000_000, "invalid nuisance instance; stop version")
            if last_event is None or last_event["kind"] != event["kind"] or last_raw != expected_raw["aggregate_u"]:
                expected_transitions.append(k)
                transition = transition_map.get(k)
                demand(transition is not None, "missing transition evidence")
                demand(transition["old_u"] == last_raw and transition["new_u"] == expected_raw["aggregate_u"] and transition["old_q"] == (None if last_event is None else last_event["q"]) and transition["new_q"] == event["q"], "prototype evidence mismatch")
                demand(transition["D_numerator"] == distance and transition["D_denominator"] == 24_000_000 and transition["allowed_history_sha256"] == history.hexdigest(), "distance/history evidence mismatch")
                if member == "regular":
                    representation_loss += "REPRESENTATION_LOSS" in transition["representation_flags"]
                    material_onsets += transition["controller_target"] == "OBSERVABLE_MATERIAL_ONSET"
            last_event, last_raw = event, expected_raw["aggregate_u"]
        demand(list(transition_map) == expected_transitions and info["kind_counts"] == counts, "transition/coverage ledger mismatch")
        demand(info["unknown_history_start"] == (tau if family == "F12" else None), "unknown suffix mismatch")
        demand(info["gap"] == ([1,16,64,256][run%4] if family == "F09" else None), "gap mismatch")
        primary = "".join(targets)
        stream_hash = digest(stream)
        demand(stream_hash not in histories or histories[stream_hash] == primary, "identical allowed streams have conflicting primary targets")
        histories[stream_hash] = primary
        if family == "F11":
            if member == "regular":
                previous_f11 = (split, run, stream, hashes, primary)
            else:
                demand(previous_f11 == (split, run, stream, hashes, primary), "jitter twin payload/history mismatch")
                twins += 1
        payload_ticks += len(actual_lines)
    # Revalidation can see these three existing seal files; no extras allowed.
    actual_paths = {p.relative_to(bundle).as_posix() for p in bundle.rglob("*") if p.is_file()}
    demand(actual_paths - {"seal.json", "s20-validation.json"} == expected_paths, "unexpected or missing dataset file")
    if (bundle / "seal.json").exists():
        sealed = json.loads((bundle / "seal.json").read_bytes())
        demand(sealed["status"] == "SEALED_S20_S30_PENDING", "seal status mismatch")
        for relative, pin in sealed["files"].items():
            data = (bundle / relative).read_bytes()
            demand(pin == {"bytes": len(data), "sha256": digest(data)}, "seal mismatch")
    return {"protocol_id": "A5_PROTOCOL_V1", "state": "S20", "status": "PASS",
            "stream_count": len(entries), "primary_runs": 1144, "jitter_twins": twins,
            "payload_ticks": payload_ticks, "wire_keys": ["v", "k", "kind", "q"],
            "raw_recipe_and_exact_normalization": "PASS", "permitted_payload_evaluator_leaks": 0,
            "stream_and_per_payload_hashes": "PASS", "jitter_payload_invariance": "PASS",
            "equal_stream_primary_target_conflicts": 0,
            "constructed_ledger_material_onsets": material_onsets,
            "constructed_ledger_representation_loss_transitions": representation_loss,
            "S30_label_stable_context_and_split_validation": "PENDING",
            "controller_execution": False, "locked_controller_outcomes": False}
