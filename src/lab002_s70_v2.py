"""LAB-002 Protocol V2 locked recovery helpers.

Historical V1 code is imported read-only.  V2 changes the validity CPU ceiling
to 600 seconds and uses fresh V2 commitment/PRNG domains and batch identities.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import time
from typing import Mapping

import lab002_synthetic_isolation as _isolation
import lab002_synthetic_s20 as s20
from lab002_code_s40 import encode_actions
from lab002_s60_shared import SharedRunnerPool, frozen_sources
from lab002_s70_locked import (
    build_material,
    load_locked_tapes,
    public_generation_seal,
    sha,
    write_locked_material,
)


PROTOCOL_ID = "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2"
V2_CPU_LIMIT_SECONDS = 600.0
V1_CPU_LIMIT_SECONDS = 0.100
RSS_LIMIT_BYTES = 64 * 1024 * 1024
COMMIT_DOMAIN = b"LabFlyBain/LAB-002/V2/locked-seed-commit/v1\0"
PRNG_DOMAIN = b"LabFlyBain/LAB-002/V2/prng-master/v1\0"
BATCH_IDS = ("LAB002-V2-LOCKED-A", "LAB002-V2-LOCKED-B")


class V2Invalid(ValueError):
    pass


@dataclass(frozen=True)
class V2LockedSecret:
    batch_id: str
    salt: bytes
    seed: bytes

    def __post_init__(self):
        if self.batch_id not in BATCH_IDS:
            raise V2Invalid("V2_BATCH_ID")
        if type(self.salt) is not bytes or len(self.salt) != 32:
            raise V2Invalid("V2_SALT_LENGTH")
        if type(self.seed) is not bytes or len(self.seed) < 32:
            raise V2Invalid("V2_SEED_LENGTH")


def json_bytes(obj: object) -> bytes:
    return (
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def seed_commitment(secret: V2LockedSecret) -> str:
    return sha(
        COMMIT_DOMAIN
        + secret.batch_id.encode("utf-8")
        + b"\0"
        + secret.salt
        + secret.seed
    )


def derive_prng_master(secret: V2LockedSecret) -> int:
    digest = hashlib.sha256(
        PRNG_DOMAIN
        + secret.batch_id.encode("utf-8")
        + b"\0"
        + secret.salt
        + secret.seed
    ).digest()
    return int.from_bytes(digest[:8], "little")


def load_secret_file(path: Path) -> V2LockedSecret:
    obj = json.loads(path.read_bytes())
    if set(obj) != {"batch_id", "salt_hex", "seed_hex"}:
        raise V2Invalid("V2_SECRET_FILE_FIELDS")
    try:
        salt = bytes.fromhex(obj["salt_hex"])
        seed = bytes.fromhex(obj["seed_hex"])
    except (TypeError, ValueError) as exc:
        raise V2Invalid("V2_SECRET_FILE_HEX") from exc
    return V2LockedSecret(obj["batch_id"], salt, seed)


def _one_column_balanced_accuracy(columns: Mapping[str, list[tuple[int, int]]]) -> float:
    if not columns:
        return 0.5
    scores = []
    for pairs in columns.values():
        targets = [pair[0] for pair in pairs]
        decoys = [pair[1] for pair in pairs]
        column = targets + decoys
        n = len(targets)
        values = sorted(set(column))
        thresholds = (
            [float("-inf")]
            + [(a + b) / 2 for a, b in zip(values, values[1:])]
            + [float("inf")]
        )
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
                scores.append((tp / n + tn / n) / 2)
    return max(scores, default=0.5)
def validate_locked_episodes(
    episodes: tuple[s20.Episode, ...], master: int, split: str
) -> dict:
    if split not in BATCH_IDS:
        raise V2Invalid("V2_LOCKED_SPLIT")
    if len(episodes) != 448:
        raise V2Invalid("V2_EPISODE_COUNT")
    ids = [ep.sidecar["episode_id"] for ep in episodes]
    if len(set(ids)) != 448:
        raise V2Invalid("V2_EPISODE_ID_COLLISION")
    counts = {"positive": 0, "paired_decoy": 0, "background_negative": 0}
    family_counts = {
        name: {"positive": 0, "paired_decoy": 0, "background_negative": 0}
        for name in s20.FAMILY_NAMES
    }
    by_address = {}
    leakage_columns: dict[str, list[tuple[int, int]]] = {}

    for ep in episodes:
        sc = ep.sidecar
        expected_role = (
            "positive" if sc["episode_index"] < 16
            else "paired_decoy" if sc["episode_index"] < 32
            else "background_negative"
        )
        if sc["role"] != expected_role:
            raise V2Invalid("V2_ROLE_ADDRESS_MISMATCH")
        if (
            sc["split_namespace"] != split
            or sc["episode_id"]
            != s20.episode_id(master, sc["family_index"], sc["episode_index"])
        ):
            raise V2Invalid("V2_SIDECAR_ADDRESS_MISMATCH")
        counts[sc["role"]] += 1
        family_counts[s20.FAMILY_NAMES[sc["family_index"]]][sc["role"]] += 1
        rows = s20.decode_tape(ep.tape)
        if len(rows) != 256 or ep.tape_sha256 != sha(ep.tape):
            raise V2Invalid("V2_TAPE_SHAPE_OR_HASH")
        if any(set(row) != s20.FIELDS for row in rows):
            raise V2Invalid("V2_OBSERVATION_FIELD_LEAK")
        truth = s20.evaluate_episode(ep.tape, sc)
        if sc["role"] == "positive":
            if truth["first_sufficient_tick"] != sc["target"]["first_sufficient_tick"]:
                raise V2Invalid("V2_TARGET_WITNESS_MISMATCH")
            group = sc["candidate_group"]
            tick = truth["first_sufficient_tick"]
            if s20._witness(rows[:tick], sc["family_index"], group) is not None:
                raise V2Invalid("V2_FUTURE_PREFIX_LEAK")
        elif truth.get("target") is not None:
            raise V2Invalid("V2_UNEXPECTED_NEGATIVE_TARGET")
        by_address[(sc["family_index"], sc["episode_index"])] = ep

    if counts != {"positive": 112, "paired_decoy": 112, "background_negative": 224}:
        raise V2Invalid("V2_ROLE_COUNTS")

    for family, name in enumerate(s20.FAMILY_NAMES):
        if family_counts[name] != {
            "positive": 16, "paired_decoy": 16, "background_negative": 32
        }:
            raise V2Invalid("V2_FAMILY_ROLE_COUNTS")
        for pair in range(16):
            a = by_address[(family, pair)]
            b = by_address[(family, pair + 16)]
            sa, sb = a.sidecar, b.sidecar
            aa, ab = sa["audit"], sb["audit"]
            if not sa["pair_id"] or sa["pair_id"] != sb["pair_id"]:
                raise V2Invalid("V2_PAIR_IDENTITY")
            for key in (
                "candidate_group", "start_tick", "scheduled_recipe_records",
                "received_recipe_records", "scheduled_background_records",
                "dropped_recipe_indices", "background_fingerprint",
            ):
                if sa[key] != sb[key]:
                    raise V2Invalid("V2_PAIR_NUISANCE_" + key)
            for key in ("group_totals", "sorted_intensities", "sorted_missing_counts"):
                if aa[key] != ab[key]:
                    raise V2Invalid("V2_PAIR_AUDIT_" + key)
            if a.tape == b.tape:
                raise V2Invalid("V2_TARGET_DECOY_IDENTICAL")
            if family in (4, 6) and aa["tick_intensity_multisets"] != ab["tick_intensity_multisets"]:
                raise V2Invalid("V2_COOCCURRENCE_NUISANCE")
            for key in (
                "candidate_group", "start_tick", "scheduled_recipe_records",
                "received_recipe_records", "scheduled_background_records",
            ):
                leakage_columns.setdefault(key, []).append((sa[key], sb[key]))
            leakage_columns.setdefault("dropped_recipe_count", []).append(
                (len(sa["dropped_recipe_indices"]), len(sb["dropped_recipe_indices"]))
            )
            for group, (lval, rval) in enumerate(zip(aa["group_totals"], ab["group_totals"])):
                for metric, (lv, rv) in zip(
                    ("received_count", "intensity_sum"), zip(lval, rval)
                ):
                    leakage_columns.setdefault(f"group_{group}_{metric}", []).append((lv, rv))
            for index, (lv, rv) in enumerate(zip(aa["sorted_intensities"], ab["sorted_intensities"])):
                leakage_columns.setdefault(f"sorted_intensity_{index}", []).append((lv, rv))
            for index, (lv, rv) in enumerate(zip(aa["sorted_missing_counts"], ab["sorted_missing_counts"])):
                leakage_columns.setdefault(f"sorted_missing_{index}", []).append((lv, rv))
            if family in (4, 6):
                for tick, (lrow, rrow) in enumerate(
                    zip(aa["tick_intensity_multisets"], ab["tick_intensity_multisets"])
                ):
                    leakage_columns.setdefault(f"cooccurrence_count_{tick}", []).append(
                        (len(lrow), len(rrow))
                    )
                    leakage_columns.setdefault(f"cooccurrence_intensity_{tick}", []).append(
                        (sum(lrow), sum(rrow))
                    )

    max_ba = _one_column_balanced_accuracy(leakage_columns)
    if max_ba > 0.55:
        raise V2Invalid("V2_ONE_COLUMN_LABEL_LEAKAGE")
    return {
        "episode_count": 448,
        "roles": counts,
        "per_family": family_counts,
        "unique_episode_ids": 448,
        "prefix_witnesses": 112,
        "pair_checks": 112,
        "schema_rows": 448 * 256,
        "nuisance_scalar_count": len(leakage_columns),
        "max_one_column_nuisance_balanced_accuracy": max_ba,
    }
def _relabel_material_protocol_v2(material: Mapping[str, object]) -> dict:
    """Change only manifest protocol labels; preserve corpus/truth bytes exactly."""
    out = dict(material)
    visible_manifest = dict(out["visible_manifest"])
    truth_manifest = dict(out["truth_manifest"])
    visible_manifest["protocol_id"] = PROTOCOL_ID
    truth_manifest["protocol_id"] = PROTOCOL_ID
    out["visible_manifest"] = visible_manifest
    out["truth_manifest"] = truth_manifest
    return out


def generate_locked_material(
    secret: V2LockedSecret, *, provenance: Mapping[str, object] | None = None
) -> dict:
    master = derive_prng_master(secret)
    episodes = s20.generate_dev_split(master, secret.batch_id)
    quality = validate_locked_episodes(episodes, master, secret.batch_id)
    material = _relabel_material_protocol_v2(
        build_material(
            episodes, master, secret.batch_id, provenance=provenance
        )
    )
    repeats = s20.generate_dev_split(master, secret.batch_id)
    if [e.tape_sha256 for e in episodes] != [e.tape_sha256 for e in repeats]:
        raise V2Invalid("V2_REGENERATION_MISMATCH")
    return {
        **material,
        "quality": quality,
        "master": master,
        "commitment": seed_commitment(secret),
        "episode_hashes": [e.tape_sha256 for e in episodes],
    }


class V2SharedRunnerPool(SharedRunnerPool):
    """S60 runner mechanics with a scoped V2 600-second CPU validity gate."""

    def __init__(self):
        if abs(_isolation.CPU_LIMIT_SECONDS - V1_CPU_LIMIT_SECONDS) > 1e-12:
            raise V2Invalid("V2_EXPECTED_V1_CPU_LIMIT")
        self._v2_old_cpu_limit = _isolation.CPU_LIMIT_SECONDS
        _isolation.CPU_LIMIT_SECONDS = V2_CPU_LIMIT_SECONDS
        try:
            super().__init__()
        except BaseException:
            _isolation.CPU_LIMIT_SECONDS = self._v2_old_cpu_limit
            raise
        self._v2_closed = False

    @property
    def isolation_summary(self) -> dict:
        out = dict(super().isolation_summary)
        out["protocol_id"] = PROTOCOL_ID
        out["child_cpu_hard_ceiling_seconds"] = V2_CPU_LIMIT_SECONDS
        out["child_peak_rss_hard_ceiling_bytes"] = RSS_LIMIT_BYTES
        out["tick_watchdog_seconds"] = _isolation.TICK_TIMEOUT_SECONDS
        out["tick_watchdog_role"] = "fail-closed hang/safety watchdog; not a scientific latency budget"
        return out

    def close(self) -> None:
        if self._v2_closed:
            return
        try:
            super().close()
        finally:
            _isolation.CPU_LIMIT_SECONDS = self._v2_old_cpu_limit
            self._v2_closed = True


def _measure_encoder_once(tape: bytes) -> dict:
    wall0 = time.perf_counter_ns()
    cpu0 = time.process_time_ns()
    decoded = s20.decode_tape(tape)
    cpu1 = time.process_time_ns()
    wall1 = time.perf_counter_ns()
    if len(decoded) != 256:
        raise V2Invalid("V2_ENCODER_ROWS")
    return {
        "encoder_cpu_seconds": (cpu1 - cpu0) / 1_000_000_000,
        "encoder_wall_seconds": (wall1 - wall0) / 1_000_000_000,
        "encoder_started_perf_counter_ns": wall0,
        "encoder_finished_perf_counter_ns": wall1,
    }


def _finish_child(runner: V2SharedRunnerPool, lane: int, tape: bytes, source: str):
    actions, resource = runner.run_prevalidated(lane, tape, source)
    return actions, resource, time.perf_counter_ns()


def run_locked_episode(
    runner: V2SharedRunnerPool,
    tape: bytes,
    *,
    code_lane: int,
    fly_lane: int,
) -> dict:
    if {code_lane, fly_lane} != {0, 1}:
        raise V2Invalid("V2_LANE_ASSIGNMENT")
    code_source, fly_source = frozen_sources()
    wall0 = time.perf_counter_ns()
    encoder = _measure_encoder_once(tape)
    tape_sha = sha(tape)
    with ThreadPoolExecutor(max_workers=2) as pool:
        fc = pool.submit(_finish_child, runner, code_lane, tape, code_source)
        ff = pool.submit(_finish_child, runner, fly_lane, tape, fly_source)
        code_actions, code_resource, code_done = fc.result()
        fly_actions, fly_resource, fly_done = ff.result()

    code_bytes = encode_actions(code_actions)
    fly_bytes = encode_actions(fly_actions)
    for name, resource in (("CODE", code_resource), ("FLY", fly_resource)):
        if resource["input_sha256"] != tape_sha or resource["consumed_sha256"] != tape_sha:
            raise V2Invalid("V2_" + name + "_INPUT_PARITY")
        if resource["affinity_mask"] != 1:
            raise V2Invalid("V2_" + name + "_AFFINITY")
        if resource["process_cpu_seconds"] > V2_CPU_LIMIT_SECONDS:
            raise V2Invalid("V2_" + name + "_CPU_CEILING")
        if resource["peak_rss_bytes"] > RSS_LIMIT_BYTES:
            raise V2Invalid("V2_" + name + "_RSS_CEILING")
        if not resource["identity"]["is_app_container"]:
            raise V2Invalid("V2_" + name + "_APPCONTAINER")

    return {
        "tape_sha256": tape_sha,
        "encoder": encoder,
        "code": {
            "lane": code_lane,
            "actions_hex": code_bytes.hex(),
            "action_sha256": sha(code_bytes),
            "resource": code_resource,
            "end_to_end_cpu_seconds": encoder["encoder_cpu_seconds"] + code_resource["process_cpu_seconds"],
            "end_to_end_wall_seconds": (code_done - wall0) / 1_000_000_000,
        },
        "fly": {
            "lane": fly_lane,
            "actions_hex": fly_bytes.hex(),
            "action_sha256": sha(fly_bytes),
            "resource": fly_resource,
            "end_to_end_cpu_seconds": encoder["encoder_cpu_seconds"] + fly_resource["process_cpu_seconds"],
            "end_to_end_wall_seconds": (fly_done - wall0) / 1_000_000_000,
        },
        "pair_wall_seconds": (max(code_done, fly_done) - wall0) / 1_000_000_000,
    }
def run_locked_batch(batch_root: Path, batch_id: str) -> dict:
    if batch_id not in BATCH_IDS:
        raise V2Invalid("V2_BATCH_ID")
    tapes = load_locked_tapes(batch_root, batch_id)
    rows = []
    with V2SharedRunnerPool() as runner:
        isolation = runner.isolation_summary
        for item in tapes:
            ordinal = item["ordinal"]
            code_lane = ordinal & 1
            fly_lane = 1 - code_lane
            try:
                row = run_locked_episode(
                    runner,
                    item["tape"],
                    code_lane=code_lane,
                    fly_lane=fly_lane,
                )
            except BaseException as exc:
                raise V2Invalid(
                    f"V2_LOCKED_EPISODE_FAILURE:ordinal={ordinal}:"
                    f"{type(exc).__module__}.{type(exc).__name__}:{exc}"
                ) from exc
            row["ordinal"] = ordinal
            rows.append(row)
    return {
        "schema_version": 1,
        "protocol_id": PROTOCOL_ID,
        "phase": "S70 / RUNNING",
        "batch_id": batch_id,
        "condition": "A",
        "code_index": 9,
        "fly_index": 1,
        "episodes": 448,
        "fresh_child_runs": 896,
        "lane_balance": {
            "code_lane_0": 224, "code_lane_1": 224,
            "fly_lane_0": 224, "fly_lane_1": 224,
        },
        "isolation": isolation,
        "runs": rows,
        "hybrid_retained": False,
        "condition_B": "NOT_MATCHED",
    }


def v2_public_generation_seal(
    batch_id: str, commitment: str, public_summary: Mapping[str, object]
) -> dict:
    if batch_id not in BATCH_IDS:
        raise V2Invalid("V2_BATCH_ID")
    out = public_generation_seal(batch_id, commitment, public_summary)
    out["protocol_id"] = PROTOCOL_ID
    return out


__all__ = [
    "PROTOCOL_ID", "V2_CPU_LIMIT_SECONDS", "RSS_LIMIT_BYTES", "BATCH_IDS",
    "V2Invalid", "V2LockedSecret", "seed_commitment", "derive_prng_master",
    "load_secret_file", "generate_locked_material", "write_locked_material",
    "V2SharedRunnerPool", "run_locked_episode", "run_locked_batch",
    "v2_public_generation_seal",
]
