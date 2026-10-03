"""Fresh-process raw V4 replay with observed file-read audit and matrix guard.

Run this CLI separately for each contestant. CPython's open audit events are
logged before importing the replay harness. This is local Python read evidence,
not an OS-wide file-access trace.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

def is_read_open(mode, flags) -> bool:
    # O_ACCMODE is not exposed by every Windows Python build.
    access_mask = os.O_RDONLY | os.O_WRONLY | os.O_RDWR
    return (isinstance(mode, str) and ("r" in mode or "+" in mode)) or (
        mode is None and flags & access_mask != os.O_WRONLY)

def replay(player: str, trial: str) -> dict:
    reads: set[str] = set()
    blocked: list[str] = []
    def audit(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes)):
            return
        path, mode, flags = os.fsdecode(args[0]), args[1], args[2]
        reading = is_read_open(mode, flags)
        if not reading:
            return
        absolute = str(Path(path).resolve())
        if "news-matrix-" in absolute.casefold() or Path(path).name.casefold() == "runtime-prior.json":
            blocked.append(absolute)
            raise RuntimeError("matrix_runtime_read_forbidden")
        reads.add(absolute)
    sys.addaudithook(audit)
    path = Path(__file__).with_name("angle_probe_v4.py")
    spec = importlib.util.spec_from_file_location("audited_probe", path)
    probe = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(probe)
    dest = probe.arena.WORKSPACE / "artifacts/code-fly-expansion-v4" / trial
    if dest.exists():
        raise ValueError("trial_exists_choose_fresh_name")
    try:
        result = probe.replay(player, trial, 40)
    finally:
        if dest.exists():
            report = {"scope":"CPython open hook installed before harness import and kept for full replay; matrix reads raise. This excludes OS/native-extension reads.",
                      "player":player,"trial":trial,"read_paths":sorted(reads),
                      "matrix_read_attempts":blocked,"no_matrix_read_observed":not blocked,
                      "audit_wrapper_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
            with (dest / "runtime-read-audit.json").open("x", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--player", choices=("code","fly"),required=True)
    p.add_argument("--trial", required=True)
    a=p.parse_args()
    print(json.dumps(replay(a.player,a.trial),ensure_ascii=False))
