"""Independent A5 Protocol V1 S30 label/stable-context/split validator.

This checker intentionally imports no generator, S20 validator, contestant, or
controller code. It reads the sealed bundle's stored contestant bytes plus
evaluator raw/ledger evidence, independently derives final controller-facing
label semantics and stable-context eligibility, and writes a compact external
label overlay plus a deterministic aggregate report.

Usage:
    py -3.14 tests/a5_v1/check_s30.py BUNDLE LABELS_OUT REPORT_OUT
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

PROTOCOL_ID = "A5_PROTOCOL_V1"
PROTOCOL_SHA256 = "797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739"
TICKS = 1024
D_NUISANCE_MAX = 6_000_000       # D <= 0.25, denominator 24,000,000
D_MATERIAL_MIN = 48_000_000      # D >= 2.0
MAIN_MATERIAL = ("F02", "F03", "F04", "F06", "F07", "F10", "F11")
STABLE_FAMILIES = tuple(f"F{i:02}" for i in range(1, 13))
FAMILIES = tuple(f"F{i:02}" for i in range(1, 14))
SPLIT_RUNS = {"dev": 24, "locked": 64}


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def demand(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def file_pin(path: Path) -> dict:
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha(data)}


def q_distance(a: list[int] | None, b: list[int] | None) -> int | None:
    if a is None or b is None:
        return None
    return sum(abs(x - y) for x, y in zip(a, b))


def raw_material(old_u: list[int] | None, new_u: list[int] | None) -> bool:
    if old_u is None or new_u is None:
        return False
    diff = sum(abs(x - y) for x, y in zip(old_u, new_u))
    old_sum = sum(old_u)
    return diff > 0 if old_sum == 0 else 5 * diff >= old_sum


def compress_ticks(ticks: list[int]) -> list[list[int]]:
    if not ticks:
        return []
    out: list[list[int]] = []
    start = previous = ticks[0]
    for tick in ticks[1:]:
        if tick == previous + 1:
            previous = tick
            continue
        out.append([start, previous])
        start = previous = tick
    out.append([start, previous])
    return out


def expected_registry_keys() -> list[tuple[str, str, int, str]]:
    return [
        (split, family, run, member)
        for split, count in SPLIT_RUNS.items()
        for family in FAMILIES
        for run in range(count)
        for member in (("regular", "jitter") if family == "F11" else ("regular",))
    ]


def transition_expectation(
    family: str,
    k: int,
    kind: str,
    previous_kind: str | None,
    previous_q: list[int] | None,
    q: list[int] | None,
    tainted: bool,
) -> tuple[str, str]:
    if tainted:
        return "UNKNOWN_HISTORY", "UNKNOWN_HISTORY"
    if family == "F13":
        return "REPRESENTATION_ONLY", "REPRESENTATION_ONLY"
    if k == 0:
        return "INITIAL", "INITIAL"
    if kind == "SILENCE":
        return "KNOWN_SILENCE", "KNOWN_SILENCE"
    if previous_kind == "SILENCE":
        return "KNOWN_GAP_REAPPEARANCE", "KNOWN_GAP_REAPPEARANCE"
    if family == "F08":
        return "NO_MATERIAL_ONSET", "BOUNDED_NUISANCE"
    distance = q_distance(previous_q, q)
    if distance is not None and distance >= D_MATERIAL_MIN:
        return "OBSERVABLE_MATERIAL_ONSET", "OBSERVABLE_MATERIAL_ONSET"
    if distance == 0:
        return "NO_MATERIAL_ONSET", "OBSERVABLE_CONTINUATION"
    return "AMBIGUOUS_MATERIALITY", "AMBIGUOUS_MATERIALITY"


def validate_stream(bundle: Path, entry: dict) -> tuple[dict, dict]:
    split, family, run, member = (
        entry["split"], entry["family"], entry["run"], entry["member"]
    )
    identity = f"{family}-{run}-{member}"
    wire_rel = f"{split}/contestant/{identity}.jsonl"
    raw_rel = f"{split}/evaluator/{identity}.raw.jsonl"
    ledger_rel = f"{split}/evaluator/{identity}.ledger.json"

    wire_path, raw_path, ledger_path = bundle / wire_rel, bundle / raw_rel, bundle / ledger_rel
    for relative, path in ((wire_rel, wire_path), (raw_rel, raw_path), (ledger_rel, ledger_path)):
        demand(file_pin(path) == entry["files"][relative], f"registry pin mismatch: {relative}")

    ledger = json.loads(ledger_path.read_bytes())
    ledger_transitions = {row["k"]: row for row in ledger["transitions"]}
    demand(len(ledger_transitions) == len(ledger["transitions"]), f"duplicate ledger transition: {identity}")

    history = hashlib.sha256()
    previous_kind: str | None = None
    previous_q: list[int] | None = None
    previous_u: list[int] | None = None

    regime_q: list[int] | None = None
    regime_u: list[int] | None = None
    obs_streak = 0
    tainted = False

    stable_repeat: list[int] = []
    stable_nuisance: list[int] = []
    material_onsets: list[dict] = []
    reappearances: list[dict] = []
    ambiguous: list[dict] = []
    raw_audit: list[dict] = []
    classes = Counter()
    transition_ticks: list[int] = []
    kind_counts = Counter()
    first_unknown: int | None = None

    with wire_path.open("rb") as wire_file, raw_path.open("rb") as raw_file:
        wire_lines = raw_lines = 0
        for k, (line, raw_line) in enumerate(zip(wire_file, raw_file, strict=True)):
            wire_lines += 1
            raw_lines += 1
            demand(k < TICKS, f"too many ticks: {identity}")
            event = json.loads(line)
            raw = json.loads(raw_line)
            demand(event["k"] == raw["k"] == k, f"clock/order mismatch: {identity}/{k}")
            kind, q, u = event["kind"], event["q"], raw["aggregate_u"]
            kind_counts[kind] += 1
            history.update(line)

            if kind == "UNKNOWN":
                if first_unknown is None:
                    first_unknown = k
                tainted = True

            changed = previous_kind is None or kind != previous_kind or u != previous_u
            if changed:
                transition_ticks.append(k)
                ledger_row = ledger_transitions.get(k)
                demand(ledger_row is not None, f"missing ledger transition: {identity}/{k}")
                expected_target, expected_accounting = transition_expectation(
                    family, k, kind, previous_kind, previous_q, q, tainted
                )
                demand(
                    ledger_row["controller_target"] == expected_target,
                    f"controller target mismatch: {identity}/{k}",
                )
                demand(
                    ledger_row["accounting_class"] == expected_accounting,
                    f"accounting class mismatch: {identity}/{k}",
                )
                demand(
                    ledger_row["old_u"] == previous_u
                    and ledger_row["new_u"] == u
                    and ledger_row["old_q"] == previous_q
                    and ledger_row["new_q"] == q,
                    f"transition prototypes mismatch: {identity}/{k}",
                )
                adjacent_d = q_distance(previous_q, q)
                demand(
                    ledger_row["D_numerator"] == adjacent_d
                    and ledger_row["D_denominator"] == 24_000_000,
                    f"transition distance evidence mismatch: {identity}/{k}",
                )
                demand(
                    ledger_row["allowed_history_sha256"] == history.hexdigest(),
                    f"history hash mismatch: {identity}/{k}",
                )

                is_raw_material = raw_material(previous_u, u)
                expected_flags: list[str] = []
                if kind == "OBS" and u is not None and max(u) == min(u):
                    expected_flags.append("DEGENERATE_ENCODING")
                if is_raw_material and adjacent_d is not None and adjacent_d < D_MATERIAL_MIN:
                    expected_flags.append(
                        "REPRESENTATION_LOSS" if adjacent_d == 0 else "REPRESENTATION_AMBIGUOUS"
                    )
                demand(
                    ledger_row["raw_material_change"] == is_raw_material
                    and ledger_row["representation_flags"] == expected_flags,
                    f"raw/representation audit mismatch: {identity}/{k}",
                )
                if is_raw_material or expected_flags:
                    raw_audit.append(
                        {
                            "k": k,
                            "raw_material": is_raw_material,
                            "adjacent_D_numerator": adjacent_d,
                            "flags": expected_flags,
                        }
                    )

            if tainted:
                classes["UNKNOWN_HISTORY"] += 1
                obs_streak = 0
            elif family == "F13":
                classes["REPRESENTATION_ONLY"] += 1
                obs_streak = 0
            elif k == 0:
                demand(kind == "OBS", f"initial tick not OBS: {identity}")
                classes["INITIAL"] += 1
                regime_q = q
                regime_u = u
                obs_streak = 1
            elif kind == "SILENCE":
                classes["KNOWN_SILENCE"] += 1
                obs_streak = 0
            elif previous_kind == "SILENCE":
                demand(regime_q is not None and q is not None, f"missing gap prototype: {identity}/{k}")
                proto_d = q_distance(regime_q, q)
                classes["KNOWN_GAP_REAPPEARANCE"] += 1
                reappearances.append(
                    {
                        "k": k,
                        "old_regime_q": regime_q,
                        "new_regime_q": q,
                        "old_regime_u": regime_u,
                        "new_regime_u": u,
                        "D_numerator": proto_d,
                    }
                )
                regime_q, regime_u = q, u
                obs_streak = 1
            else:
                demand(kind == "OBS" and q is not None and regime_q is not None, f"invalid known OBS state: {identity}/{k}")
                proto_d = q_distance(regime_q, q)
                demand(proto_d is not None, f"missing prototype distance: {identity}/{k}")
                if proto_d >= D_MATERIAL_MIN:
                    classes["OBSERVABLE_MATERIAL_ONSET"] += 1
                    material_onsets.append(
                        {
                            "k": k,
                            "old_regime_q": regime_q,
                            "new_regime_q": q,
                            "old_regime_u": regime_u,
                            "new_regime_u": u,
                            "D_numerator": proto_d,
                        }
                    )
                    regime_q, regime_u = q, u
                    obs_streak = 1
                elif proto_d > D_NUISANCE_MAX:
                    classes["AMBIGUOUS_MATERIALITY"] += 1
                    ambiguous.append(
                        {
                            "k": k,
                            "old_regime_q": regime_q,
                            "new_q": q,
                            "D_numerator": proto_d,
                        }
                    )
                    regime_q, regime_u = q, u
                    obs_streak = 1
                else:
                    classes["NO_MATERIAL_ONSET"] += 1
                    obs_streak += 1
                    if obs_streak >= 128:
                        if proto_d == 0:
                            stable_repeat.append(k)
                        else:
                            stable_nuisance.append(k)

            previous_kind, previous_q, previous_u = kind, q, u

        demand(wire_lines == raw_lines == TICKS, f"run length mismatch: {identity}")

    demand(transition_ticks == list(ledger_transitions), f"transition set mismatch: {identity}")
    demand({kind: kind_counts[kind] for kind in ("OBS", "SILENCE", "UNKNOWN")} == ledger["kind_counts"], f"kind count mismatch: {identity}")
    demand(
        ledger["quality_weight"] == (0 if member == "jitter" or family == "F13" else 1),
        f"quality weight mismatch: {identity}",
    )

    if family == "F08":
        demand(not material_onsets and not ambiguous, f"F08 left nuisance regime: {identity}")
    if family in ("F05", "F13"):
        demand(not material_onsets, f"representation family gained material onset: {identity}")
    if family == "F12":
        demand(first_unknown == ledger["tau"] == ledger["unknown_history_start"], f"F12 first UNKNOWN mismatch: {identity}")
        demand(classes["UNKNOWN_HISTORY"] == TICKS - first_unknown, f"F12 suffix length mismatch: {identity}")
    else:
        demand(first_unknown is None and ledger["unknown_history_start"] is None, f"unexpected UNKNOWN: {identity}")
    if family == "F09":
        expected_gap = [1, 16, 64, 256][run % 4]
        demand(classes["KNOWN_SILENCE"] == expected_gap, f"F09 gap length mismatch: {identity}")
        demand(len(reappearances) == 1, f"F09 reappearance count mismatch: {identity}")
        demand(reappearances[0]["D_numerator"] == 0, f"F09 reappearance prototype changed: {identity}")

    controller_label = {
        "protocol_id": PROTOCOL_ID,
        "split": split,
        "family": family,
        "run": run,
        "member": member,
        "quality_weight": ledger["quality_weight"],
        "initial": [] if family == "F13" else [0],
        "material_onsets": material_onsets,
        "reappearances": reappearances,
        "ambiguous": ambiguous,
        "stable_repeat_ranges": compress_ticks(stable_repeat),
        "stable_nuisance_ranges": compress_ticks(stable_nuisance),
        "unknown_history_start": ledger["unknown_history_start"],
        "raw_audit": raw_audit,
    }

    controller_signature = canonical(
        {
            "initial": controller_label["initial"],
            "material_onsets": [(x["k"], x["D_numerator"]) for x in material_onsets],
            "reappearances": [(x["k"], x["D_numerator"]) for x in reappearances],
            "ambiguous": [(x["k"], x["D_numerator"]) for x in ambiguous],
            "stable_repeat_ranges": controller_label["stable_repeat_ranges"],
            "stable_nuisance_ranges": controller_label["stable_nuisance_ranges"],
            "unknown_history_start": controller_label["unknown_history_start"],
        }
    )

    summary = {
        "stream_sha256": file_pin(wire_path)["sha256"],
        "controller_signature_sha256": sha(controller_signature),
        "material_onsets": len(material_onsets),
        "stable_repeat": len(stable_repeat),
        "stable_nuisance": len(stable_nuisance),
        "stable_total": len(stable_repeat) + len(stable_nuisance),
        "reappearances": len(reappearances),
        "ambiguous": len(ambiguous),
        "raw_material_transitions": sum(x["raw_material"] for x in raw_audit),
        "representation_loss": sum("REPRESENTATION_LOSS" in x["flags"] for x in raw_audit),
        "representation_ambiguous": sum("REPRESENTATION_AMBIGUOUS" in x["flags"] for x in raw_audit),
        "unknown_history_ticks": classes["UNKNOWN_HISTORY"],
        "silence_ticks": classes["KNOWN_SILENCE"],
        "initial_count": classes["INITIAL"],
    }
    return controller_label, summary


def main(bundle: Path, labels_out: Path, report_out: Path) -> None:
    demand(not labels_out.exists() and not report_out.exists(), "outputs already exist")
    manifest_bytes = (bundle / "dataset-manifest.json").read_bytes()
    validation_bytes = (bundle / "s20-validation.json").read_bytes()
    seal_bytes = (bundle / "seal.json").read_bytes()
    registry_bytes = (bundle / "split-registry.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    s20_validation = json.loads(validation_bytes)
    sealed = json.loads(seal_bytes)
    registry = json.loads(registry_bytes)

    actual_seal_files = {
        name: file_pin(bundle / name)
        for name in ("dataset-manifest.json", "split-registry.json", "s20-validation.json")
    }
    demand(
        sealed.get("protocol_id") == PROTOCOL_ID
        and sealed.get("state") == "S20"
        and sealed.get("status") == "SEALED_S20_S30_PENDING"
        and sealed.get("files") == actual_seal_files,
        "D-074 seal chain mismatch",
    )
    demand(
        manifest.get("protocol_id") == PROTOCOL_ID
        and manifest.get("state") == "S20"
        and manifest.get("protocol", {}).get("sha256") == PROTOCOL_SHA256
        and manifest.get("registry")
        == {"path": "split-registry.json", "bytes": len(registry_bytes), "sha256": sha(registry_bytes)}
        and not any(manifest.get("claims", {}).values()),
        "D-074 dataset manifest mismatch",
    )
    demand(
        s20_validation.get("protocol_id") == PROTOCOL_ID
        and s20_validation.get("state") == "S20"
        and s20_validation.get("status") == "PASS"
        and s20_validation.get("S30_label_stable_context_and_split_validation") == "PENDING",
        "D-074 S20 validation status mismatch",
    )
    demand(registry["protocol_id"] == PROTOCOL_ID, "protocol id mismatch")
    demand(
        [(e["split"], e["family"], e["run"], e["member"]) for e in registry["streams"]]
        == expected_registry_keys(),
        "split registry identity/order mismatch",
    )

    per_family: dict[str, dict[str, Counter]] = {
        split: {family: Counter() for family in FAMILIES} for split in SPLIT_RUNS
    }
    gap_runs = {"dev": Counter(), "locked": Counter()}
    controller_by_stream_hash: dict[str, tuple[str, str, str]] = {}
    exact_stream_collisions = 0
    cross_split_stream_collisions = 0
    cross_split_nonrepresentation_collisions = 0
    jitter_summaries: dict[tuple[str, int], dict] = {}
    label_lines: list[bytes] = []

    for entry in registry["streams"]:
        label, summary = validate_stream(bundle, entry)
        label_lines.append(canonical(label))
        split, family, run, member = entry["split"], entry["family"], entry["run"], entry["member"]

        old = controller_by_stream_hash.get(summary["stream_sha256"])
        if old is None:
            controller_by_stream_hash[summary["stream_sha256"]] = (split, family, summary["controller_signature_sha256"])
        else:
            exact_stream_collisions += 1
            old_split, old_family, old_signature = old
            if old_split != split:
                cross_split_stream_collisions += 1
                if old_family != "F13" or family != "F13":
                    cross_split_nonrepresentation_collisions += 1
            demand(old_signature == summary["controller_signature_sha256"], "identical contestant stream has conflicting controller labels")

        if family == "F11":
            key = (split, run)
            if member == "regular":
                jitter_summaries[key] = summary
            else:
                regular = jitter_summaries[key]
                for field in (
                    "stream_sha256",
                    "controller_signature_sha256",
                    "material_onsets",
                    "stable_repeat",
                    "stable_nuisance",
                    "stable_total",
                    "reappearances",
                    "ambiguous",
                    "unknown_history_ticks",
                    "silence_ticks",
                    "initial_count",
                ):
                    demand(summary[field] == regular[field], f"F11 twin label mismatch: {split}/{run}/{field}")

        if member == "regular":
            stats = per_family[split][family]
            for field in (
                "material_onsets",
                "stable_repeat",
                "stable_nuisance",
                "stable_total",
                "reappearances",
                "ambiguous",
                "raw_material_transitions",
                "representation_loss",
                "representation_ambiguous",
                "unknown_history_ticks",
                "silence_ticks",
                "initial_count",
            ):
                stats[field] += summary[field]
            stats["runs"] += 1
            if family == "F09":
                gap_runs[split][[1, 16, 64, 256][run % 4]] += 1

    labels_bytes = b"".join(label_lines)
    with labels_out.open("xb") as stream:
        stream.write(labels_bytes)

    locked_material_gate = {
        family: {
            "count": per_family["locked"][family]["material_onsets"],
            "minimum": 32,
            "pass": per_family["locked"][family]["material_onsets"] >= 32,
        }
        for family in MAIN_MATERIAL
    }
    locked_stable_gate = {
        family: {
            "count": per_family["locked"][family]["stable_total"],
            "minimum": 512,
            "pass": per_family["locked"][family]["stable_total"] >= 512,
        }
        for family in STABLE_FAMILIES
    }
    locked_gap_gate = {
        str(gap): {"runs": gap_runs["locked"][gap], "minimum": 16, "pass": gap_runs["locked"][gap] >= 16}
        for gap in (1, 16, 64, 256)
    }

    demand(all(x["pass"] for x in locked_material_gate.values()), "minimum material evidence failed")
    demand(all(x["pass"] for x in locked_stable_gate.values()), "minimum stable evidence failed")
    demand(all(x["pass"] for x in locked_gap_gate.values()), "minimum F09 gap evidence failed")
    demand(per_family["locked"]["F05"]["material_onsets"] == 0, "F05 material denominator not zero")
    demand(per_family["locked"]["F13"]["material_onsets"] == 0, "F13 material denominator not zero")
    demand(per_family["locked"]["F13"]["stable_total"] == 0, "F13 stable denominator not excluded")

    report = {
        "protocol_id": PROTOCOL_ID,
        "state": "S30",
        "status": "PASS",
        "protocol_sha256": PROTOCOL_SHA256,
        "validator_source": file_pin(Path(__file__)),
        "registry": {"bytes": len(registry_bytes), "sha256": sha(registry_bytes)},
        "s20_bundle_pins": {
            name: file_pin(bundle / name)
            for name in ("dataset-manifest.json", "s20-validation.json", "seal.json")
        },
        "streams": len(registry["streams"]),
        "primary_runs": sum(SPLIT_RUNS.values()) * 13,
        "jitter_twins": sum(SPLIT_RUNS.values()),
        "labels_overlay": {"bytes": len(labels_bytes), "sha256": sha(labels_bytes), "lines": len(label_lines)},
        "per_family_primary": {
            split: {family: dict(per_family[split][family]) for family in FAMILIES}
            for split in SPLIT_RUNS
        },
        "minimum_evidence": {
            "locked_material_onsets": locked_material_gate,
            "locked_stable_ticks": locked_stable_gate,
            "locked_F09_gap_runs": locked_gap_gate,
        },
        "split_integrity": {
            "expected_dev_primary": 312,
            "expected_locked_primary": 832,
            "expected_dev_jitter": 24,
            "expected_locked_jitter": 64,
            "F11_twin_non_double_weighted": True,
            "F13_controller_denominator_excluded": True,
            "exact_stream_collision_count": exact_stream_collisions,
            "cross_split_exact_stream_collision_count": cross_split_stream_collisions,
            "cross_split_nonrepresentation_collision_count": cross_split_nonrepresentation_collisions,
            "identical_stream_controller_label_conflicts": 0,
        },
        "label_semantics": {
            "material_threshold_D": 2.0,
            "nuisance_max_D": 0.25,
            "stable_context_consecutive_known_OBS": 128,
            "unknown_suffix_quarantined": True,
            "gap_reappearance_separate": True,
            "F05_representation_loss_no_hidden_FN": True,
            "F13_representation_only": True,
            "final_D_uses_stationary_regime_prototypes": True,
            "S20_ledger_adjacent_D_is_construction_evidence_not_final_gap_D": True,
        },
        "controller_execution": False,
        "calibration": False,
        "locked_controller_outcomes": False,
        "S30_exit": "DATA_QUALITY_CHECKS_PASS",
    }
    with report_out.open("xb") as stream:
        stream.write(canonical(report))
    print(canonical(report).decode("utf-8"), end="")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: check_s30.py BUNDLE LABELS_OUT REPORT_OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
