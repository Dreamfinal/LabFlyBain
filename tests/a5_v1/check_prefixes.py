"""Independent allowed-prefix/primary-target audit, S20 only; no controllers.

Usage: python tests/a5_v1/check_prefixes.py BUNDLE REPORT
Final label/stable-context/split adjudication remains S30 work.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def check(bundle: Path) -> dict:
    registry = json.loads((bundle / "split-registry.json").read_bytes())
    prefixes = {}
    checked = 0
    mapping = {"UNKNOWN_HISTORY": "U", "REPRESENTATION_ONLY": "R", "INITIAL": "I",
               "KNOWN_SILENCE": "S", "KNOWN_GAP_REAPPEARANCE": "G",
               "OBSERVABLE_MATERIAL_ONSET": "M", "NO_MATERIAL_ONSET": "-",
               "AMBIGUOUS_MATERIALITY": "A"}
    for entry in registry["streams"]:
        wire = next(p for p in entry["files"] if "/contestant/" in p)
        ledger = next(p for p in entry["files"] if p.endswith(".ledger.json"))
        transitions = {e["k"]: e for e in json.loads((bundle / ledger).read_bytes())["transitions"]}
        history = hashlib.sha256()
        tainted = False
        previous = None
        for line in (bundle / wire).read_bytes().splitlines(keepends=True):
            event = json.loads(line)
            history.update(line)
            tainted |= event["kind"] == "UNKNOWN"
            distance = None if previous is None or previous["q"] is None or event["q"] is None else sum(abs(a-b) for a,b in zip(previous["q"], event["q"]))
            if tainted:
                target = "U"
            elif event["kind"] == "SILENCE":
                target = "S"
            elif not any(event["q"]):
                target = "R"
            elif event["k"] == 0:
                target = "I"
            elif previous["kind"] == "SILENCE":
                target = "G"
            else:
                target = "M" if distance >= 48_000_000 else "-"
            key = history.digest()
            if key in prefixes and prefixes[key] != target:
                raise ValueError("conflicting primary targets on identical allowed prefixes")
            prefixes[key] = target
            if event["k"] in transitions and mapping[transitions[event["k"]]["controller_target"]] != target:
                raise ValueError("primary target contradicts permitted history")
            checked += 1
            previous = event
    if checked != 1_261_568:
        raise ValueError("incomplete bundle for prefix audit")
    return {"status": "PASS", "prefixes_checked": checked, "unique_prefixes": len(prefixes),
            "conflicting_primary_targets": 0, "primary_transition_target_projection": "PASS",
            "stable_context_and_S30_label_validation": "PENDING", "controller_execution": False}


if __name__ == "__main__":
    result = check(Path(sys.argv[1]))
    data = (json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")
    with Path(sys.argv[2]).open("xb") as stream:
        stream.write(data)
    print(data.decode("ascii"), end="")
