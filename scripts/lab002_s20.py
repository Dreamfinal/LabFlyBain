"""S20 gate, implementation pin, and reproducible DEVELOPMENT corpus CLI."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import lab002_synthetic_s20 as s20

MANIFEST = ROOT / "experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json"
PIN_DIR = ROOT / "experiments/LAB-002-social-news-radar/manifests/s20-implementation"
PINS = PIN_DIR / "implementation-pins.json"
DEFAULT_OUT = ROOT / "data/processed/lab002_s20_dev"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def git_blob_bytes(path: str, content: bytes | None = None) -> tuple[bytes, str]:
    """Return Git-clean blob bytes for a worktree path, independent of checkout EOLs."""
    raw = (ROOT / path).read_bytes() if content is None else content
    blob_id = subprocess.check_output(
        ["git", "hash-object", "-w", f"--path={path}", "--stdin"],
        cwd=ROOT, input=raw,
    ).decode("ascii").strip()
    blob = subprocess.check_output(["git", "cat-file", "blob", blob_id], cwd=ROOT)
    return blob, blob_id


def freeze_audit() -> dict:
    frozen = json.loads(MANIFEST.read_text(encoding="utf-8"))
    source = frozen["frozen_source"]["source_commit"]
    checked = []
    for item in frozen["pinned_files"]:
        blob = subprocess.check_output(["git", "cat-file", "blob", f"{source}:{item['path']}"], cwd=ROOT)
        ref = subprocess.check_output(["git", "rev-parse", f"{source}:{item['path']}"], cwd=ROOT, text=True).strip()
        if len(blob) != item["bytes"] or sha(blob) != item["sha256"] or ref != item["git_blob_sha1"]:
            raise RuntimeError("FROZEN_SOURCE_PIN_MISMATCH:" + item["path"])
        checked.append(item["path"])
    return {"source_commit": source, "checked_count": len(checked), "checked_paths": checked}


def run_gate1() -> dict:
    frozen = freeze_audit()
    commands = [
        [sys.executable, "-m", "unittest", "discover", "-s", "tests/synthetic_attention_s20", "-v"],
        [sys.executable, "-m", "unittest", "discover", "-s", "tests/synthetic_attention_d128", "-v"],
        [sys.executable, "-m", "unittest", "tests.synthetic_attention_d124.test_contract", "-v"],
    ]
    outputs = []
    for command in commands:
        completed = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True)
        outputs.append({"command": " ".join(command), "exit_code": completed.returncode,
                        "output": completed.stdout})
        if completed.returncode:
            raise RuntimeError("GATE1_TEST_FAILURE\n" + completed.stdout)
    counts = [int(__import__("re").search(r"Ran (\d+) tests?", item["output"]).group(1)) for item in outputs]
    return {"freeze": frozen, "tests": outputs, "new_tests_passed": counts[0],
            "isolation_tests_passed": counts[1],
            "d124_static_tests_passed": counts[2], "gate1_status": "PASS"}


def write_implementation_pins(evidence: dict) -> dict:
    if evidence.get("gate1_status") != "PASS":
        raise RuntimeError("GATE1_REQUIRED_BEFORE_PIN")
    sources = ["src/lab002_synthetic_s20.py", "src/lab002_synthetic_isolation.py",
               "scripts/lab002_s20.py", "tests/synthetic_attention_s20/test_implementation.py",
               "tests/synthetic_attention_d128/test_isolation.py"]
    files = []
    for rel in sources:
        content, blob_id = git_blob_bytes(rel)
        files.append({"path": rel, "bytes": len(content), "sha256": sha(content),
                      "git_blob_sha1": blob_id})
    result = {
        "schema_version": 1,
        "gate": "S20_GATE_1_IMPLEMENTATION_PIN",
        "protocol_id": "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
        "frozen_manifest": str(MANIFEST.relative_to(ROOT)).replace("\\", "/"),
        "frozen_source_commit": evidence["freeze"]["source_commit"],
        "interpreter": {"implementation": platform.python_implementation(),
                        "version": platform.python_version(),
                        "executable": str(Path(sys.executable).resolve())},
        "dependencies": {"runtime": "Python standard library only",
                          "windows_tools": ["AppContainer Win32 APIs", "icacls.exe"],
                          "third_party": []},
        "isolation_runtime": {"mechanism": "Windows AppContainer low-integrity process",
                              "windows_version": platform.platform(),
                              "process_creation": "CreateProcessW + PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES",
                              "filesystem_access": "package-SID read/execute ACL on pinned Python runtime only; temporary ACL removed on runner close",
                              "capabilities_granted": [], "network_access": False,
                              "child_handles": ["stdin", "stdout", "stderr"],
                              "child_environment": ["SystemRoot", "WINDIR", "PATH", "USERPROFILE",
                                                    "LOCALAPPDATA", "APPDATA", "TEMP", "TMP"]},
        "conformance": {"new_tests": evidence["new_tests_passed"],
                        "isolation_tests": evidence["isolation_tests_passed"],
                        "d124_static_tests": evidence["d124_static_tests_passed"],
                        "freeze_manifest_pins": evidence["freeze"]["checked_count"]},
        "files": files,
        "corpus_generated": False,
    }
    PIN_DIR.mkdir(parents=True, exist_ok=True)
    PINS.write_bytes(json_bytes(result))
    return result


def verify_implementation_pins() -> dict:
    pin = json.loads(PINS.read_text(encoding="utf-8"))
    if pin["protocol_id"] != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1":
        raise RuntimeError("IMPLEMENTATION_PIN_PROTOCOL_MISMATCH")
    if pin["interpreter"]["implementation"] != platform.python_implementation() or pin["interpreter"]["version"] != platform.python_version():
        raise RuntimeError("IMPLEMENTATION_RUNTIME_MISMATCH")
    for item in pin["files"]:
        data, blob_id = git_blob_bytes(item["path"])
        if (len(data) != item["bytes"] or sha(data) != item["sha256"]
                or blob_id != item.get("git_blob_sha1")):
            raise RuntimeError("IMPLEMENTATION_FILE_PIN_MISMATCH:" + item["path"])
    return pin


def validate_development(episodes: tuple[s20.Episode, ...], split: str) -> dict:
    if len(episodes) != 448:
        raise RuntimeError("DEV_EPISODE_COUNT")
    ids = [ep.sidecar["episode_id"] for ep in episodes]
    if len(set(ids)) != 448:
        raise RuntimeError("EPISODE_ID_COLLISION")
    counts = {"positive": 0, "paired_decoy": 0, "background_negative": 0}
    family_counts = {name: dict(positive=0, paired_decoy=0, background_negative=0) for name in s20.FAMILY_NAMES}
    by_address = {}
    for ep in episodes:
        sc = ep.sidecar
        expected_role = ("positive" if sc["episode_index"] < 16 else
                         "paired_decoy" if sc["episode_index"] < 32 else "background_negative")
        if sc["role"] != expected_role:
            raise RuntimeError("DEV_ROLE_ADDRESS_MISMATCH")
        if sc["split_namespace"] != split or sc["episode_id"] != s20.episode_id(s20.DEV_MASTER, sc["family_index"], sc["episode_index"]):
            raise RuntimeError("SIDE_CAR_ADDRESS_MISMATCH")
        counts[sc["role"]] += 1
        family_counts[s20.FAMILY_NAMES[sc["family_index"]]][sc["role"]] += 1
        rows = s20.decode_tape(ep.tape)
        if len(rows) != 256 or ep.tape_sha256 != sha(ep.tape):
            raise RuntimeError("TAPE_SHAPE_OR_HASH")
        if any(set(row) != s20.FIELDS for row in rows):
            raise RuntimeError("OBSERVATION_FIELD_LEAK")
        truth = s20.evaluate_episode(ep.tape, sc)
        if sc["role"] == "positive":
            if truth["first_sufficient_tick"] != sc["target"]["first_sufficient_tick"]:
                raise RuntimeError("TARGET_WITNESS_MISMATCH")
            group = sc["candidate_group"]
            t = truth["first_sufficient_tick"]
            if s20._witness(rows[:t], sc["family_index"], group) is not None:
                raise RuntimeError("FUTURE_PREFIX_LEAK")
        elif truth.get("target") is not None:
            raise RuntimeError("UNEXPECTED_NEGATIVE_TARGET")
        by_address[(sc["family_index"], sc["episode_index"])] = ep
    if counts != {"positive": 112, "paired_decoy": 112, "background_negative": 224}:
        raise RuntimeError("DEV_ROLE_COUNTS")
    leakage_columns = {}
    for family, name in enumerate(s20.FAMILY_NAMES):
        if family_counts[name] != {"positive": 16, "paired_decoy": 16, "background_negative": 32}:
            raise RuntimeError("DEV_FAMILY_ROLE_COUNTS:" + name)
        for pair in range(16):
            a, b = by_address[(family, pair)], by_address[(family, pair+16)]
            sa, sb = a.sidecar, b.sidecar
            aa, ab = sa["audit"], sb["audit"]
            if not sa["pair_id"] or sa["pair_id"] != sb["pair_id"]:
                raise RuntimeError("PAIR_IDENTITY_MISMATCH")
            for key in ("candidate_group", "start_tick", "scheduled_recipe_records", "received_recipe_records",
                        "scheduled_background_records", "dropped_recipe_indices", "background_fingerprint"):
                if sa[key] != sb[key]:
                    raise RuntimeError("PAIR_NUISANCE_MISMATCH:" + key)
            for key in ("group_totals", "sorted_intensities", "sorted_missing_counts"):
                if aa[key] != ab[key]:
                    raise RuntimeError("PAIR_AUDIT_MISMATCH:" + key)
            if a.tape == b.tape:
                raise RuntimeError("TARGET_DECOY_TAPES_IDENTICAL")
            if family in (4, 6) and aa["tick_intensity_multisets"] != ab["tick_intensity_multisets"]:
                raise RuntimeError("COOCCURRENCE_NUISANCE_MISMATCH")
            for key in ("candidate_group", "start_tick", "scheduled_recipe_records", "received_recipe_records",
                        "scheduled_background_records"):
                leakage_columns.setdefault(key, []).append((sa[key], sb[key]))
            leakage_columns.setdefault("dropped_recipe_count", []).append(
                (len(sa["dropped_recipe_indices"]), len(sb["dropped_recipe_indices"])))
            for group, (lval, rval) in enumerate(zip(aa["group_totals"], ab["group_totals"])):
                for metric, (lv, rv) in zip(("received_count", "intensity_sum"), zip(lval, rval)):
                    leakage_columns.setdefault(f"group_{group}_{metric}", []).append((lv, rv))
            for index, (lv, rv) in enumerate(zip(aa["sorted_intensities"], ab["sorted_intensities"])):
                leakage_columns.setdefault(f"sorted_intensity_{index}", []).append((lv, rv))
            for index, (lv, rv) in enumerate(zip(aa["sorted_missing_counts"], ab["sorted_missing_counts"])):
                leakage_columns.setdefault(f"sorted_missing_{index}", []).append((lv, rv))
            if family in (4, 6):
                for tick, (lrow, rrow) in enumerate(zip(aa["tick_intensity_multisets"], ab["tick_intensity_multisets"])):
                    leakage_columns.setdefault(f"cooccurrence_count_{tick}", []).append((len(lrow), len(rrow)))
                    leakage_columns.setdefault(f"cooccurrence_intensity_{tick}", []).append((sum(lrow), sum(rrow)))
    max_ba = one_column_balanced_accuracy(leakage_columns)
    if max_ba > 0.55:
        raise RuntimeError("ONE_COLUMN_LABEL_LEAKAGE")
    return {"episode_count": len(episodes), "roles": counts, "per_family": family_counts,
            "unique_episode_ids": len(set(ids)), "prefix_witnesses": 112,
            "pair_checks": 112, "schema_rows": 448*256,
            "nuisance_scalar_count": len(leakage_columns),
            "max_one_column_nuisance_balanced_accuracy": max_ba}


def one_column_balanced_accuracy(columns: dict[str, list[tuple[int, int]]]) -> float:
    """Maximum balanced accuracy over paired numeric nuisance scalars and thresholds."""
    if not columns:
        return 0.5
    scores = []
    for pairs in columns.values():
        targets = [pair[0] for pair in pairs]
        decoys = [pair[1] for pair in pairs]
        column = targets + decoys
        n = len(targets)
        values = sorted(set(column))
        thresholds = [float("-inf")] + [(a+b)/2 for a, b in zip(values, values[1:])] + [float("inf")]
        for threshold in thresholds:
            for high_is_target in (True, False):
                tp = tn = 0
                for i, value in enumerate(column):
                    predict_target = value > threshold
                    if not high_is_target:
                        predict_target = not predict_target
                    if i < n:
                        tp += int(predict_target)
                    else:
                        tn += int(not predict_target)
                scores.append((tp/n + tn/n)/2)
    return max(scores, default=0.5)


def assemble(episodes: tuple[s20.Episode, ...], out: Path) -> dict:
    split = "DEVELOPMENT"
    pin = verify_implementation_pins()
    provenance = {"frozen_source_commit": pin["frozen_source_commit"],
                  "implementation_pins_sha256": sha(PINS.read_bytes()),
                  "generator_sha256": next(x["sha256"] for x in pin["files"] if x["path"] == "src/lab002_synthetic_s20.py"),
                  "runtime": pin["interpreter"], "dependencies": pin["dependencies"]}
    order = s20.presentation_order(s20.DEV_MASTER)
    by_addr = {(ep.sidecar["family_index"], ep.sidecar["episode_index"]): ep for ep in episodes}
    visible_dir, evaluator_dir = out / "contestant", out / "evaluator"
    visible_dir.mkdir(parents=True, exist_ok=True)
    evaluator_dir.mkdir(parents=True, exist_ok=True)
    visible_tape = bytearray()
    visible_entries, truth_entries = [], []
    for ordinal, address in enumerate(order):
        ep = by_addr[address]
        visible_tape.extend(ep.tape)
        visible_entries.append({"presentation_ordinal": ordinal, "ticks": 256,
                                "bytes": len(ep.tape), "sha256": ep.tape_sha256})
        sc = dict(ep.sidecar)
        sc["presentation_ordinal"] = ordinal
        truth_entries.append(sc)
    visible_bytes = bytes(visible_tape)
    visible_file = visible_dir / "observations.jsonl"
    truth_file = evaluator_dir / "truth-sidecar.jsonl"
    visible_file.write_bytes(visible_bytes)
    truth_bytes = b"".join(json_bytes(row) for row in truth_entries)
    truth_file.write_bytes(truth_bytes)
    visible_manifest = {"schema_version": 1, "split_namespace": split,
                        "protocol_id": "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
                        "source_provenance": provenance,
                        "schema": s20.SCHEMA, "episode_count": 448, "ticks_per_episode": 256,
                        "rows": 114688, "presentation_order_sha256": sha(
                            "\n".join(f"{f}:{e}" for f, e in order).encode("ascii")),
                        "observations_file": "observations.jsonl", "bytes": len(visible_bytes),
                        "sha256": sha(visible_bytes), "episodes": visible_entries}
    truth_manifest = {"schema_version": 1, "custody": "EVALUATOR_ONLY",
                      "split_namespace": split, "protocol_id": "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
                      "master_seed_hex": f"0x{s20.DEV_MASTER:016X}",
                      "address_mapping": "family-major episode addresses; presentation order from frozen family=255 Fisher-Yates",
                      "source_provenance": provenance,
                      "sidecar_file": "truth-sidecar.jsonl", "records": 448,
                      "bytes": len(truth_bytes), "sha256": sha(truth_bytes)}
    (visible_dir / "manifest.json").write_bytes(json_bytes(visible_manifest))
    (evaluator_dir / "manifest.json").write_bytes(json_bytes(truth_manifest))
    return {"visible_manifest": visible_manifest, "truth_manifest": truth_manifest,
            "visible_path": str(visible_file), "truth_path": str(truth_file)}


def generate_corpus(out: Path) -> dict:
    pin = verify_implementation_pins()
    freeze = freeze_audit()
    try:
        episodes = s20.generate_dev_split(s20.DEV_MASTER, "DEVELOPMENT")
    except s20.GenerationInvalid as exc:
        failure_dir = out / "evaluator"
        failure_dir.mkdir(parents=True, exist_ok=True)
        failure = {"gate1": "PASS", "gate2": "FAIL", "reason": str(exc),
                   "master_seed_hex": f"0x{s20.DEV_MASTER:016X}",
                   "no_replacement_or_retry": True}
        (failure_dir / "generation-failure.json").write_bytes(json_bytes(failure))
        raise
    quality = validate_development(episodes, "DEVELOPMENT")
    output = assemble(episodes, out)
    # Regenerate after materialization and compare every episode byte hash.
    repeats = s20.generate_dev_split(s20.DEV_MASTER, "DEVELOPMENT")
    if [e.tape_sha256 for e in episodes] != [e.tape_sha256 for e in repeats]:
        raise RuntimeError("DEV_REGENERATION_MISMATCH")
    if output["visible_manifest"]["rows"] != 114688:
        raise RuntimeError("DEV_ROW_COUNT")
    report = {"schema_version": 1, "gate1": "PASS", "gate2": "PASS",
              "protocol_id": "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
              "split_namespace": "DEVELOPMENT", "master_seed_hex": f"0x{s20.DEV_MASTER:016X}",
              "implementation_pin": str(PINS.relative_to(ROOT)).replace("\\", "/"),
              "implementation_pin_sha256": sha(PINS.read_bytes()),
              "frozen_source_commit": freeze["source_commit"],
              "runtime": pin["interpreter"], "dependencies": pin["dependencies"],
              "quality": quality, "output": output,
              "deterministic_regeneration": "448/448 identical tape hashes",
              "locked_data_generated": False, "contestants_run": False}
    report_path = out / "evaluator" / "build-report.json"
    report_path.write_bytes(json_bytes(report))
    return report


def verify_corpus(out: Path) -> dict:
    pin = verify_implementation_pins()
    episodes = s20.generate_dev_split(s20.DEV_MASTER, "DEVELOPMENT")
    order = s20.presentation_order(s20.DEV_MASTER)
    by_addr = {(ep.sidecar["family_index"], ep.sidecar["episode_index"]): ep for ep in episodes}
    expected_visible = b"".join(by_addr[a].tape for a in order)
    visible_file = out / "contestant" / "observations.jsonl"
    if visible_file.read_bytes() != expected_visible:
        raise RuntimeError("VISIBLE_TAPE_REGENERATION_MISMATCH")
    expected_truth = []
    for ordinal, address in enumerate(order):
        sc = dict(by_addr[address].sidecar)
        sc["presentation_ordinal"] = ordinal
        expected_truth.append(sc)
    truth_file = out / "evaluator" / "truth-sidecar.jsonl"
    expected_truth_bytes = b"".join(json_bytes(row) for row in expected_truth)
    if truth_file.read_bytes() != expected_truth_bytes:
        raise RuntimeError("TRUTH_SIDECAR_REGENERATION_MISMATCH")
    visible_manifest = json.loads((out / "contestant" / "manifest.json").read_text(encoding="utf-8"))
    truth_manifest = json.loads((out / "evaluator" / "manifest.json").read_text(encoding="utf-8"))
    if visible_manifest.get("sha256") != sha(expected_visible) or visible_manifest.get("rows") != 114688:
        raise RuntimeError("VISIBLE_MANIFEST_MISMATCH")
    if truth_manifest.get("sha256") != sha(expected_truth_bytes) or truth_manifest.get("records") != 448:
        raise RuntimeError("TRUTH_MANIFEST_MISMATCH")
    return {"verified": True, "visible_sha256": sha(expected_visible),
            "truth_sha256": sha(expected_truth_bytes), "episodes": len(episodes),
            "rows": len(episodes)*256, "runtime": pin["interpreter"]}


def main(argv=None):
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("gate1", help="verify frozen sources and executable S20 conformance")
    sub.add_parser("pin-implementation", help="pin implementation after Gate 1 passes")
    gen = sub.add_parser("generate-dev", help="generate the frozen DEVELOPMENT corpus")
    gen.add_argument("--output", type=Path, default=DEFAULT_OUT)
    ver = sub.add_parser("verify-dev", help="reconstruct and verify the existing DEVELOPMENT corpus")
    ver.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    if args.command == "gate1":
        result = run_gate1()
    elif args.command == "pin-implementation":
        result = write_implementation_pins(run_gate1())
    elif args.command == "generate-dev":
        result = generate_corpus(args.output.resolve())
    else:
        result = verify_corpus(args.output.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
