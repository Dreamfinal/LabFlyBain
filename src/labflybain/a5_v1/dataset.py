"""Exclusive materialization and byte seals. Only data-stage commands exist."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

from .evidence import ledger
from .recipe import FAMILIES, SPLITS, ticks

PROTOCOL_PATH = "experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md"
EXPERIMENT = "experiments/LAB-001-fly-characterization"
COMMIT = "9672f30f2fcbb3bb89c29af6dcc5a510a22a1884"
BLOB = "606ff3c418b1dd3bcb75d3cf348ae3c38352854d"
PROTOCOL_SHA = "797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739"


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_pin(path: Path) -> dict:
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": sha(data)}


def verify_protocol(root: Path) -> dict:
    manifest = json.loads((root / EXPERIMENT / "manifests/a5-protocol-v1-freeze.json").read_bytes())
    expected = {"commit": COMMIT, "path": PROTOCOL_PATH, "git_blob_sha1": BLOB,
                "sha256": PROTOCOL_SHA, "byte_count": 34270, "encoding": "UTF-8", "line_endings": "LF"}
    if manifest["protocol_id"] != "A5_PROTOCOL_V1" or manifest["status"] != "FROZEN":
        raise ValueError("protocol not frozen")
    if any(manifest["content"].get(k) != v for k, v in expected.items()):
        raise ValueError("frozen pins changed")
    content = subprocess.check_output(["git", "cat-file", "blob", BLOB], cwd=root)
    object_id = subprocess.check_output(["git", "rev-parse", COMMIT + ":" + PROTOCOL_PATH], cwd=root).decode().strip()
    if object_id != BLOB or sha(content) != PROTOCOL_SHA or len(content) != 34270 or b"\r" in content:
        raise ValueError("frozen Git content mismatch")
    content.decode("utf-8", errors="strict")
    # A checkout conversion is detectable; Git blob remains the authority.
    if (root / PROTOCOL_PATH).read_bytes() != content:
        raise ValueError("checkout differs from authoritative blob; no normalization repair")
    return expected


def implementation_pins(root: Path) -> dict:
    paths = list((root / "src/labflybain/a5_v1").glob("*.py"))
    paths += list((root / EXPERIMENT / "a5_v1").glob("*.json"))
    paths += [root / EXPERIMENT / "manifests/a5-protocol-v1-freeze.json"]
    return {p.relative_to(root).as_posix(): file_pin(p) for p in sorted(paths)}


def runtime() -> dict:
    if platform.python_version() != "3.14.4" or sys.implementation.name != "cpython":
        raise ValueError("frozen CPython 3.14.4 unavailable; protocol edition blocked")
    if (sys.float_info.radix, sys.float_info.mant_dig, sys.float_info.rounds) != (2, 53, 1):
        raise ValueError("reference binary64 unavailable")
    return {"implementation": "CPython", "version": platform.python_version(),
            "interpreter": file_pin(Path(sys.executable)), "os": platform.platform(),
            "machine": platform.machine(),
            "scope": "integer S20 construction; controller arithmetic/sqrt/affinity/timers not qualified"}


def build(root: Path, destination: Path) -> dict:
    protocol, sources, host = verify_protocol(root), implementation_pins(root), runtime()
    # No overwrite/resume/seed substitution. Failed output is retained unsealed.
    destination.mkdir(parents=True, exist_ok=False)
    entries = []
    for split, count in SPLITS.items():
        print(f"materializing {split}: {count * 13} primary + {count} jitter streams", flush=True)
        for family in FAMILIES:
            for run in range(count):
                for member in (("regular", "jitter") if family == "F11" else ("regular",)):
                    identity = f"{family}-{run}-{member}"
                    rows = list(ticks(split, family, run, member))
                    files = {
                        f"{split}/contestant/{identity}.jsonl": b"".join(line for line, _ in rows),
                        f"{split}/evaluator/{identity}.raw.jsonl": b"".join(canonical(raw) for _, raw in rows),
                        f"{split}/evaluator/{identity}.ledger.json": canonical(ledger(split, family, run, member, rows)),
                        f"{split}/evaluator/{identity}.payload-sha256.txt": b"".join((sha(line) + "\n").encode("ascii") for line, _ in rows),
                    }
                    pins = {}
                    for relative, data in files.items():
                        path = destination / relative
                        path.parent.mkdir(parents=True, exist_ok=True)
                        with path.open("xb") as stream:
                            stream.write(data)
                        pins[relative] = {"bytes": len(data), "sha256": sha(data)}
                    entries.append({"split": split, "family": family, "run": run, "member": member,
                                    "quality_weight": 0 if member == "jitter" or family == "F13" else 1,
                                    "files": pins})
    if implementation_pins(root) != sources or runtime() != host:
        raise ValueError("source/config/runtime drift during build; output unsealed")
    registry = {"protocol_id": "A5_PROTOCOL_V1", "namespace": "A5-PCV1", "status": "FROZEN_S20",
                "primary_runs": {"dev": 312, "locked": 832}, "jitter_twins": {"dev": 24, "locked": 64},
                "streams": entries}
    registry_bytes = canonical(registry)
    (destination / "split-registry.json").write_bytes(registry_bytes)
    manifest = {"protocol_id": "A5_PROTOCOL_V1", "state": "S20", "protocol": protocol,
                "sources_config_schema": sources, "runtime": host,
                "registry": {"path": "split-registry.json", "bytes": len(registry_bytes), "sha256": sha(registry_bytes)},
                "claims": {"controllers_executed": False, "calibration": False,
                           "locked_outcomes_opened": False, "S30_labels_splits_validated": False}}
    manifest_bytes = canonical(manifest)
    (destination / "dataset-manifest.json").write_bytes(manifest_bytes)
    # Sealing happens only after independent validation; this is not yet accepted.
    return manifest


def seal(root: Path, destination: Path) -> dict:
    from .validator import validate_dataset
    report = validate_dataset(root, destination)
    report_bytes = canonical(report)
    with (destination / "s20-validation.json").open("xb") as stream:
        stream.write(report_bytes)
    value = {"protocol_id": "A5_PROTOCOL_V1", "state": "S20", "status": "SEALED_S20_S30_PENDING",
             "files": {p: file_pin(destination / p) for p in
                       ("dataset-manifest.json", "split-registry.json", "s20-validation.json")}}
    with (destination / "seal.json").open("xb") as stream:
        stream.write(canonical(value))
    return value


def dev_payloads(destination: Path, family: str, run: int, member: str = "regular"):
    """Future dev harness receives stored bytes only, never evidence/registry fields.

    This API has no locked split argument. Calibration process isolation is a
    later-state gate; a Python API is not an OS security boundary.
    """
    if family not in FAMILIES or type(run) is not int or not 0 <= run < 24:
        raise ValueError("development identity only")
    if member not in ("regular", "jitter") or (member == "jitter" and family != "F11"):
        raise ValueError("invalid member")
    from .payload import decode
    base = destination.resolve()
    seal_value = json.loads((base / "seal.json").read_bytes())
    if seal_value.get("status") != "SEALED_S20_S30_PENDING":
        raise ValueError("dataset not sealed")
    for relative, pin in seal_value["files"].items():
        if file_pin(base / relative) != pin:
            raise ValueError("metadata seal mismatch")
    registry = json.loads((base / "split-registry.json").read_bytes())
    entry = next(e for e in registry["streams"] if
                 (e["split"], e["family"], e["run"], e["member"]) == ("dev", family, run, member))
    relative = f"dev/contestant/{family}-{run}-{member}.jsonl"
    path = (base / relative).resolve()
    if not path.is_relative_to(base / "dev/contestant"):
        raise ValueError("payload path escaped development boundary")
    data = path.read_bytes()
    if {"bytes": len(data), "sha256": sha(data)} != entry["files"][relative]:
        raise ValueError("payload seal mismatch")
    lines = data.splitlines(keepends=True)
    if len(lines) != 1024:
        raise ValueError("incomplete run")
    for k, line in enumerate(lines):
        if decode(line)["k"] != k:
            raise ValueError("clock mismatch")
    yield from lines
