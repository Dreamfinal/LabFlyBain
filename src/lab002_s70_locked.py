"""LAB-002 S70 locked-batch generation/execution helpers.

This module implements only the frozen Protocol V1 locked mechanics.  It never
selects contestants, rematches comparators, or interprets locked outcomes.
Real seed/salt custody remains outside the repository until post-seal reveal.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from typing import Iterable, Mapping

import lab002_synthetic_s20 as s20


COMMIT_DOMAIN = b"LabFlyBain/LAB-002/D120/locked-seed-commit/v1\0"
PRNG_DOMAIN = b"LabFlyBain/LAB-002/D120/prng-master/v1\0"
BATCH_IDS = ("LAB002-D120-LOCKED-A", "LAB002-D120-LOCKED-B")


class S70Invalid(ValueError):
    pass


@dataclass(frozen=True)
class LockedSecret:
    batch_id: str
    salt: bytes
    seed: bytes

    def __post_init__(self):
        if self.batch_id not in BATCH_IDS:
            raise S70Invalid("LOCKED_BATCH_ID")
        if type(self.salt) is not bytes or len(self.salt) != 32:
            raise S70Invalid("LOCKED_SALT_LENGTH")
        if type(self.seed) is not bytes or len(self.seed) < 32:
            raise S70Invalid("LOCKED_SEED_LENGTH")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(obj: object) -> bytes:
    return (
        json.dumps(
            obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        + "\n"
    ).encode("utf-8")


def seed_commitment(secret: LockedSecret) -> str:
    return sha(
        COMMIT_DOMAIN
        + secret.batch_id.encode("utf-8")
        + b"\0"
        + secret.salt
        + secret.seed
    )


def derive_prng_master(secret: LockedSecret) -> int:
    digest = hashlib.sha256(
        PRNG_DOMAIN
        + secret.batch_id.encode("utf-8")
        + b"\0"
        + secret.salt
        + secret.seed
    ).digest()
    return int.from_bytes(digest[:8], "little")


def load_secret_file(path: Path) -> LockedSecret:
    obj = json.loads(path.read_bytes())
    if set(obj) != {"batch_id", "salt_hex", "seed_hex"}:
        raise S70Invalid("SECRET_FILE_FIELDS")
    try:
        salt = bytes.fromhex(obj["salt_hex"])
        seed = bytes.fromhex(obj["seed_hex"])
    except (TypeError, ValueError) as exc:
        raise S70Invalid("SECRET_FILE_HEX") from exc
    return LockedSecret(obj["batch_id"], salt, seed)


def _one_column_balanced_accuracy(
    columns: Mapping[str, list[tuple[int, int]]]
) -> float:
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
        raise S70Invalid("LOCKED_SPLIT")
    if len(episodes) != 448:
        raise S70Invalid("LOCKED_EPISODE_COUNT")
    ids = [ep.sidecar["episode_id"] for ep in episodes]
    if len(set(ids)) != 448:
        raise S70Invalid("EPISODE_ID_COLLISION")
    counts = {"positive": 0, "paired_decoy": 0, "background_negative": 0}
    family_counts = {
        name: dict(positive=0, paired_decoy=0, background_negative=0)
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
            raise S70Invalid("ROLE_ADDRESS_MISMATCH")
        if (
            sc["split_namespace"] != split
            or sc["episode_id"]
            != s20.episode_id(master, sc["family_index"], sc["episode_index"])
        ):
            raise S70Invalid("SIDECAR_ADDRESS_MISMATCH")
        counts[sc["role"]] += 1
        family_counts[s20.FAMILY_NAMES[sc["family_index"]]][sc["role"]] += 1
        rows = s20.decode_tape(ep.tape)
        if len(rows) != 256 or ep.tape_sha256 != sha(ep.tape):
            raise S70Invalid("TAPE_SHAPE_OR_HASH")
        if any(set(row) != s20.FIELDS for row in rows):
            raise S70Invalid("OBSERVATION_FIELD_LEAK")
        truth = s20.evaluate_episode(ep.tape, sc)
        if sc["role"] == "positive":
            if truth["first_sufficient_tick"] != sc["target"]["first_sufficient_tick"]:
                raise S70Invalid("TARGET_WITNESS_MISMATCH")
            g = sc["candidate_group"]
            t = truth["first_sufficient_tick"]
            if s20._witness(rows[:t], sc["family_index"], g) is not None:
                raise S70Invalid("FUTURE_PREFIX_LEAK")
        elif truth.get("target") is not None:
            raise S70Invalid("UNEXPECTED_NEGATIVE_TARGET")
        by_address[(sc["family_index"], sc["episode_index"])] = ep

    if counts != {"positive": 112, "paired_decoy": 112, "background_negative": 224}:
        raise S70Invalid("ROLE_COUNTS")
    for family, name in enumerate(s20.FAMILY_NAMES):
        if family_counts[name] != {
            "positive":16, "paired_decoy":16, "background_negative":32
        }:
            raise S70Invalid("FAMILY_ROLE_COUNTS")
        for pair in range(16):
            a = by_address[(family, pair)]
            b = by_address[(family, pair + 16)]
            sa, sb = a.sidecar, b.sidecar
            aa, ab = sa["audit"], sb["audit"]
            if not sa["pair_id"] or sa["pair_id"] != sb["pair_id"]:
                raise S70Invalid("PAIR_IDENTITY")
            for key in (
                "candidate_group","start_tick","scheduled_recipe_records",
                "received_recipe_records","scheduled_background_records",
                "dropped_recipe_indices","background_fingerprint",
            ):
                if sa[key] != sb[key]:
                    raise S70Invalid("PAIR_NUISANCE_"+key)
            for key in ("group_totals","sorted_intensities","sorted_missing_counts"):
                if aa[key] != ab[key]:
                    raise S70Invalid("PAIR_AUDIT_"+key)
            if a.tape == b.tape:
                raise S70Invalid("TARGET_DECOY_IDENTICAL")
            if family in (4,6) and aa["tick_intensity_multisets"] != ab["tick_intensity_multisets"]:
                raise S70Invalid("COOCCURRENCE_NUISANCE")
            for key in (
                "candidate_group","start_tick","scheduled_recipe_records",
                "received_recipe_records","scheduled_background_records",
            ):
                leakage_columns.setdefault(key, []).append((sa[key], sb[key]))
            leakage_columns.setdefault("dropped_recipe_count", []).append(
                (len(sa["dropped_recipe_indices"]), len(sb["dropped_recipe_indices"]))
            )
            for group,(lval,rval) in enumerate(zip(aa["group_totals"],ab["group_totals"])):
                for metric,(lv,rv) in zip(
                    ("received_count","intensity_sum"), zip(lval,rval)
                ):
                    leakage_columns.setdefault(
                        f"group_{group}_{metric}",[]
                    ).append((lv,rv))
            for index,(lv,rv) in enumerate(
                zip(aa["sorted_intensities"],ab["sorted_intensities"])
            ):
                leakage_columns.setdefault(
                    f"sorted_intensity_{index}",[]
                ).append((lv,rv))
            for index,(lv,rv) in enumerate(
                zip(aa["sorted_missing_counts"],ab["sorted_missing_counts"])
            ):
                leakage_columns.setdefault(
                    f"sorted_missing_{index}",[]
                ).append((lv,rv))
            if family in (4,6):
                for tick,(lrow,rrow) in enumerate(
                    zip(aa["tick_intensity_multisets"],ab["tick_intensity_multisets"])
                ):
                    leakage_columns.setdefault(
                        f"cooccurrence_count_{tick}",[]
                    ).append((len(lrow),len(rrow)))
                    leakage_columns.setdefault(
                        f"cooccurrence_intensity_{tick}",[]
                    ).append((sum(lrow),sum(rrow)))
    max_ba = _one_column_balanced_accuracy(leakage_columns)
    if max_ba > 0.55:
        raise S70Invalid("ONE_COLUMN_LABEL_LEAKAGE")
    return {
        "episode_count":448,
        "roles":counts,
        "per_family":family_counts,
        "unique_episode_ids":448,
        "prefix_witnesses":112,
        "pair_checks":112,
        "schema_rows":448*256,
        "nuisance_scalar_count":len(leakage_columns),
        "max_one_column_nuisance_balanced_accuracy":max_ba,
    }
def build_material(
    episodes: tuple[s20.Episode, ...],
    master: int,
    split: str,
    *,
    provenance: Mapping[str, object] | None = None,
) -> dict:
    order = s20.presentation_order(master)
    by_addr = {
        (ep.sidecar["family_index"], ep.sidecar["episode_index"]): ep
        for ep in episodes
    }
    visible = bytearray()
    visible_entries = []
    truth_entries = []
    for ordinal,address in enumerate(order):
        ep = by_addr[address]
        visible.extend(ep.tape)
        visible_entries.append({
            "presentation_ordinal":ordinal,
            "ticks":256,
            "bytes":len(ep.tape),
            "sha256":ep.tape_sha256,
        })
        sc = dict(ep.sidecar)
        sc["presentation_ordinal"] = ordinal
        truth_entries.append(sc)
    visible_bytes = bytes(visible)
    truth_bytes = b"".join(json_bytes(row) for row in truth_entries)
    prov = dict(provenance or {})
    visible_manifest = {
        "schema_version":1,
        "split_namespace":split,
        "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
        "source_provenance":prov,
        "schema":s20.SCHEMA,
        "episode_count":448,
        "ticks_per_episode":256,
        "rows":114688,
        "presentation_order_sha256":sha(
            "\n".join(f"{f}:{e}" for f,e in order).encode("ascii")
        ),
        "observations_file":"observations.jsonl",
        "bytes":len(visible_bytes),
        "sha256":sha(visible_bytes),
        "episodes":visible_entries,
    }
    truth_manifest = {
        "schema_version":1,
        "custody":"EVALUATOR_ONLY",
        "split_namespace":split,
        "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
        "address_mapping":"family-major episode addresses; presentation order from frozen family=255 Fisher-Yates",
        "source_provenance":prov,
        "sidecar_file":"truth-sidecar.jsonl",
        "records":448,
        "bytes":len(truth_bytes),
        "sha256":sha(truth_bytes),
    }
    return {
        "order":order,
        "visible_bytes":visible_bytes,
        "truth_bytes":truth_bytes,
        "visible_manifest":visible_manifest,
        "truth_manifest":truth_manifest,
    }


def generate_locked_material(
    secret: LockedSecret, *, provenance: Mapping[str, object] | None = None
) -> dict:
    master = derive_prng_master(secret)
    episodes = s20.generate_dev_split(master, secret.batch_id)
    quality = validate_locked_episodes(episodes, master, secret.batch_id)
    material = build_material(
        episodes, master, secret.batch_id, provenance=provenance
    )
    repeats = s20.generate_dev_split(master, secret.batch_id)
    if [e.tape_sha256 for e in episodes] != [e.tape_sha256 for e in repeats]:
        raise S70Invalid("LOCKED_REGENERATION_MISMATCH")
    return {
        **material,
        "quality":quality,
        "master":master,
        "commitment":seed_commitment(secret),
        "episode_hashes":[e.tape_sha256 for e in episodes],
    }


def write_locked_material(material: Mapping[str, object], out: Path) -> dict:
    contestant = out / "contestant"
    evaluator = out / "evaluator"
    contestant.mkdir(parents=True, exist_ok=False)
    evaluator.mkdir(parents=True, exist_ok=False)
    visible = material["visible_bytes"]
    truth = material["truth_bytes"]
    (contestant / "observations.jsonl").write_bytes(visible)
    (evaluator / "truth-sidecar.jsonl").write_bytes(truth)
    (contestant / "manifest.json").write_bytes(
        json_bytes(material["visible_manifest"])
    )
    (evaluator / "manifest.json").write_bytes(
        json_bytes(material["truth_manifest"])
    )
    internal = {
        "schema_version":1,
        "split_namespace":material["visible_manifest"]["split_namespace"],
        "prng_master_hex":f"0x{material['master']:016X}",
        "seed_commitment":material["commitment"],
        "quality":material["quality"],
        "deterministic_regeneration":"448/448 identical tape hashes",
        "visible_sha256":sha(visible),
        "truth_sha256":sha(truth),
    }
    (evaluator / "generation-internal.json").write_bytes(json_bytes(internal))
    return {
        "split_namespace":material["visible_manifest"]["split_namespace"],
        "episodes":448,
        "rows":114688,
        "visible_bytes":len(visible),
        "visible_sha256":sha(visible),
        "truth_bytes":len(truth),
        "truth_sha256":sha(truth),
        "contestant_manifest_sha256":sha(
            json_bytes(material["visible_manifest"])
        ),
        "evaluator_manifest_sha256":sha(
            json_bytes(material["truth_manifest"])
        ),
        "quality":material["quality"],
    }

from concurrent.futures import ThreadPoolExecutor
import time

from lab002_code_s40 import encode_actions
from lab002_s60_shared import SharedRunnerPool, frozen_sources


def load_locked_tapes(batch_root: Path, expected_batch_id: str) -> tuple[dict, ...]:
    contestant = batch_root / "contestant"
    manifest = json.loads((contestant / "manifest.json").read_bytes())
    if manifest.get("split_namespace") != expected_batch_id:
        raise S70Invalid("LOCKED_MANIFEST_SPLIT")
    observations = (contestant / "observations.jsonl").read_bytes()
    if len(observations) != manifest.get("bytes") or sha(observations) != manifest.get("sha256"):
        raise S70Invalid("LOCKED_VISIBLE_MANIFEST_HASH")
    lines = observations.splitlines(keepends=True)
    entries = manifest.get("episodes", [])
    if len(entries) != 448 or len(lines) != 448 * 256:
        raise S70Invalid("LOCKED_VISIBLE_SHAPE")
    out = []
    for ordinal, entry in enumerate(entries):
        tape = b"".join(lines[ordinal * 256:(ordinal + 1) * 256])
        digest = sha(tape)
        if (
            entry.get("presentation_ordinal") != ordinal
            or entry.get("ticks") != 256
            or entry.get("bytes") != len(tape)
            or entry.get("sha256") != digest
        ):
            raise S70Invalid("LOCKED_VISIBLE_EPISODE_PIN")
        out.append({"ordinal":ordinal, "tape":tape, "tape_sha256":digest})
    return tuple(out)


def _measure_encoder_once(tape: bytes) -> dict:
    wall0 = time.perf_counter_ns()
    cpu0 = time.process_time_ns()
    decoded = s20.decode_tape(tape)
    cpu1 = time.process_time_ns()
    wall1 = time.perf_counter_ns()
    if len(decoded) != 256:
        raise S70Invalid("ENCODER_ROWS")
    return {
        "encoder_cpu_seconds":(cpu1-cpu0)/1_000_000_000,
        "encoder_wall_seconds":(wall1-wall0)/1_000_000_000,
        "encoder_started_perf_counter_ns":wall0,
        "encoder_finished_perf_counter_ns":wall1,
    }


def _finish_locked_child(
    runner: SharedRunnerPool, lane: int, tape: bytes, source: str
):
    actions, resource = runner.run_prevalidated(lane, tape, source)
    return actions, resource, time.perf_counter_ns()


def run_locked_episode(
    runner: SharedRunnerPool,
    tape: bytes,
    *,
    code_lane: int,
    fly_lane: int,
) -> dict:
    if {code_lane, fly_lane} != {0,1}:
        raise S70Invalid("LANE_ASSIGNMENT")
    code_source, fly_source = frozen_sources()
    wall0 = time.perf_counter_ns()
    encoder = _measure_encoder_once(tape)
    tape_sha = sha(tape)
    with ThreadPoolExecutor(max_workers=2) as pool:
        fc = pool.submit(_finish_locked_child, runner, code_lane, tape, code_source)
        ff = pool.submit(_finish_locked_child, runner, fly_lane, tape, fly_source)
        code_actions, code_resource, code_done = fc.result()
        fly_actions, fly_resource, fly_done = ff.result()
    code_bytes = encode_actions(code_actions)
    fly_bytes = encode_actions(fly_actions)
    for name, resource in (("CODE",code_resource),("FLY",fly_resource)):
        if (
            resource.get("input_sha256") != tape_sha
            or resource.get("consumed_sha256") != tape_sha
        ):
            raise S70Invalid(name+"_INPUT_PARITY")
        if resource.get("affinity_mask") != 1:
            raise S70Invalid(name+"_AFFINITY")
        if resource.get("process_cpu_seconds",999) > 0.1:
            raise S70Invalid(name+"_CPU_CEILING")
        if resource.get("peak_rss_bytes",999999999) > 67108864:
            raise S70Invalid(name+"_RSS_CEILING")
        if not resource.get("identity",{}).get("is_app_container"):
            raise S70Invalid(name+"_APPCONTAINER")
    return {
        "tape_sha256":tape_sha,
        "encoder":encoder,
        "code":{
            "lane":code_lane,
            "actions_hex":code_bytes.hex(),
            "action_sha256":sha(code_bytes),
            "resource":code_resource,
            "end_to_end_cpu_seconds":encoder["encoder_cpu_seconds"]+code_resource["process_cpu_seconds"],
            "end_to_end_wall_seconds":(code_done-wall0)/1_000_000_000,
        },
        "fly":{
            "lane":fly_lane,
            "actions_hex":fly_bytes.hex(),
            "action_sha256":sha(fly_bytes),
            "resource":fly_resource,
            "end_to_end_cpu_seconds":encoder["encoder_cpu_seconds"]+fly_resource["process_cpu_seconds"],
            "end_to_end_wall_seconds":(fly_done-wall0)/1_000_000_000,
        },
        "pair_wall_seconds":(max(code_done,fly_done)-wall0)/1_000_000_000,
    }


def run_locked_batch(batch_root: Path, batch_id: str) -> dict:
    tapes = load_locked_tapes(batch_root, batch_id)
    rows = []
    with SharedRunnerPool() as runner:
        isolation = runner.isolation_summary
        for item in tapes:
            ordinal = item["ordinal"]
            code_lane = ordinal & 1
            fly_lane = 1 - code_lane
            row = run_locked_episode(
                runner, item["tape"], code_lane=code_lane, fly_lane=fly_lane
            )
            row["ordinal"] = ordinal
            rows.append(row)
    return {
        "schema_version":1,
        "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
        "phase":"S70 / RUNNING",
        "batch_id":batch_id,
        "condition":"A",
        "code_index":9,
        "fly_index":1,
        "episodes":448,
        "fresh_child_runs":896,
        "lane_balance":{
            "code_lane_0":224,"code_lane_1":224,
            "fly_lane_0":224,"fly_lane_1":224,
        },
        "isolation":isolation,
        "runs":rows,
        "hybrid_retained":False,
        "condition_B":"NOT_MATCHED",
    }


def public_generation_seal(
    batch_id: str, commitment: str, public_summary: Mapping[str, object]
) -> dict:
    return {
        "schema_version":1,
        "batch_id":batch_id,
        "seed_commitment":commitment,
        "episodes":public_summary["episodes"],
        "rows":public_summary["rows"],
        "visible_bytes":public_summary["visible_bytes"],
        "visible_sha256":public_summary["visible_sha256"],
        "truth_bytes":public_summary["truth_bytes"],
        "truth_sha256":public_summary["truth_sha256"],
        "contestant_manifest_sha256":public_summary["contestant_manifest_sha256"],
        "evaluator_manifest_sha256":public_summary["evaluator_manifest_sha256"],
        "quality":public_summary["quality"],
    }
