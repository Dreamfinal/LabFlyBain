"""Evaluator-only prototype/onset ledger; no controller or quality calculation.

Stable-context/quality denominators are deliberately left to S30 validation.
This S20 ledger records actual transitions and histories, including raw aliases.
"""
from __future__ import annotations

import hashlib

from .payload import decode, normalize
from .recipe import parameters


def ledger(split: str, family: str, run: int, member: str, rows: list[tuple[bytes, dict]]) -> dict:
    p, tau = parameters(split, family, run)
    prototype_a = normalize([1000 if i in p[:6] else 0 for i in range(24)])
    history = hashlib.sha256()
    transitions = []
    previous_raw, previous_q, previous_kind = None, None, None
    tainted = False
    kinds = {"OBS": 0, "SILENCE": 0, "UNKNOWN": 0}
    for line, raw in rows:
        event = decode(line)
        history.update(line)
        k, kind, q = event["k"], event["kind"], event["q"]
        kinds[kind] += 1
        tainted = tainted or kind == "UNKNOWN"
        if family == "F08" and tau <= k < tau + 192:
            if sum(abs(x - y) for x, y in zip(prototype_a, q)) > 6_000_000:
                raise ValueError("invalid F08 nuisance instance; version blocked")
        changed = kind != previous_kind or raw["aggregate_u"] != previous_raw
        if changed:
            numerator = None if previous_q is None or q is None else sum(abs(x-y) for x, y in zip(previous_q, q))
            old_mean_sum = None if previous_raw is None else sum(previous_raw)
            raw_diff_sum = None if previous_raw is None or raw["aggregate_u"] is None else sum(abs(x-y) for x, y in zip(previous_raw, raw["aggregate_u"]))
            raw_material = raw_diff_sum is not None and (
                raw_diff_sum > 0 if old_mean_sum == 0 else 5 * raw_diff_sum >= old_mean_sum)
            flags = []
            if kind == "OBS" and max(raw["aggregate_u"]) == min(raw["aggregate_u"]):
                flags.append("DEGENERATE_ENCODING")
            if raw_material and numerator is not None and numerator < 48_000_000:
                flags.append("REPRESENTATION_LOSS" if numerator == 0 else "REPRESENTATION_AMBIGUOUS")
            if tainted:
                target = "UNKNOWN_HISTORY"
            elif family == "F13":
                target = "REPRESENTATION_ONLY"
            elif k == 0:
                target = "INITIAL"
            elif kind == "SILENCE":
                target = "KNOWN_SILENCE"
            elif previous_kind == "SILENCE":
                target = "KNOWN_GAP_REAPPEARANCE"
            elif family == "F08":
                target = "BOUNDED_NUISANCE"
            elif numerator is not None and numerator >= 48_000_000:
                target = "OBSERVABLE_MATERIAL_ONSET"
            elif numerator == 0:
                target = "OBSERVABLE_CONTINUATION"
            else:
                target = "AMBIGUOUS_MATERIALITY"
            accounting_class = target
            if target in ("BOUNDED_NUISANCE", "OBSERVABLE_CONTINUATION", "AMBIGUOUS_MATERIALITY"):
                target = "NO_MATERIAL_ONSET" if target != "AMBIGUOUS_MATERIALITY" else "AMBIGUOUS_MATERIALITY"
            transitions.append({"k": k, "kind": kind, "old_u": previous_raw,
                                "new_u": raw["aggregate_u"], "old_q": previous_q, "new_q": q,
                                "D_numerator": numerator, "D_denominator": 24_000_000,
                                "raw_difference_sum": raw_diff_sum, "old_raw_sum": old_mean_sum,
                                "raw_material_change": raw_material, "representation_flags": flags,
                                "controller_target": target,
                                "accounting_class": accounting_class,
                                "allowed_history_sha256": history.hexdigest()})
        previous_raw, previous_q, previous_kind = raw["aggregate_u"], q, kind
    return {"protocol_id": "A5_PROTOCOL_V1", "split": split, "family": family,
            "run": run, "member": member, "tau": tau, "permutation": p,
            "quality_weight": 0 if member == "jitter" or family == "F13" else 1,
            "gap": (1, 16, 64, 256)[run % 4] if family == "F09" else None,
            "kind_counts": kinds, "unknown_history_start": tau if family == "F12" else None,
            "prototype_A_q": prototype_a,
            "status": "S20_CONSTRUCTED_S30_LABEL_VALIDATION_PENDING",
            "transitions": transitions}
