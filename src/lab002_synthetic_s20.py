"""LAB-002 Protocol V1 synthetic data mechanics (S20 only).

This module implements generation, canonical observations, hidden evaluator truth,
and causal replay. It intentionally contains no Code/Fly contestant policies.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re
from typing import Callable, Iterable, Mapping, Sequence


MASK64 = (1 << 64) - 1
M = 0xD2B74407B1CE6E93
E = 0xCA5A826395121157
S = 0x9E3779B97F4A7C15
O = 0xBF58476D1CE4E5B9
R = 0x94D049BB133111EB
SCHEMA = "lab002.synthetic.obs.v1"
FIELDS = frozenset(("schema", "tick", "elapsed_ticks", "missing_count",
                    "coverage_milli", "group_intensity_milli", "group_count"))
DEV_MASTER = 0x00000000D118D001
FAMILY_NAMES = ("F1", "F2", "F3", "F4", "F5", "F6", "F7")
START_BOUNDS = ((32, 192), (32, 192), (16, 128), (32, 192),
                (32, 192), (32, 192), (32, 192))


class GenerationInvalid(ValueError):
    """A deterministic fail-closed generation or validation failure."""


def mix(x: int) -> int:
    x = (x + S) & MASK64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return (z ^ (z >> 31)) & MASK64


def addressed(master: int, family: int, slot: int, stream: int,
              ordinal: int, retry: int = 0) -> int:
    if not 0 <= master <= MASK64 or min(family, slot, stream, ordinal, retry) < 0:
        raise GenerationInvalid("INVALID_ADDRESS")
    address = (master ^ ((family + 1) * M) ^ ((slot + 1) * E)
               ^ (stream * S) ^ (ordinal * O) ^ (retry * R)) & MASK64
    return mix(address)


def bounded(master: int, family: int, slot: int, stream: int,
            ordinal: int, n: int) -> tuple[int, int, int]:
    if type(n) is not int or n <= 0:
        raise GenerationInvalid("INVALID_BOUND")
    threshold = (1 << 64) % n
    retry = 0
    while True:
        raw = addressed(master, family, slot, stream, ordinal, retry)
        if raw >= threshold:
            return raw % n, retry, raw
        retry += 1


def _json_line(row: Mapping[str, object]) -> bytes:
    return json.dumps(row, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8") + b"\n"


def validate_row(row: object) -> dict:
    if type(row) is not dict or set(row) != FIELDS:
        raise GenerationInvalid("OBSERVATION_FIELDS")
    if row["schema"] != SCHEMA or type(row["schema"]) is not str:
        raise GenerationInvalid("OBSERVATION_SCHEMA")
    bounds = {"tick": (0, 255), "elapsed_ticks": (1, 256),
              "missing_count": (0, 64), "coverage_milli": (0, 1000)}
    for key, (lo, hi) in bounds.items():
        value = row[key]
        if type(value) is not int or not lo <= value <= hi:
            raise GenerationInvalid("OBSERVATION_" + key.upper())
    for key, hi in (("group_intensity_milli", 4000), ("group_count", 4)):
        values = row[key]
        if type(values) is not list or len(values) != 16 or any(
                type(v) is not int or not 0 <= v <= hi for v in values):
            raise GenerationInvalid("OBSERVATION_" + key.upper())
    return row


def _unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise GenerationInvalid("DUPLICATE_JSON_KEY")
        out[key] = value
    return out


def decode_tape(tape: bytes) -> tuple[dict, ...]:
    if type(tape) is not bytes or not tape or tape.startswith(b"\xef\xbb\xbf") or b"\r" in tape:
        raise GenerationInvalid("NONCANONICAL_TAPE")
    chunks = tape.splitlines(keepends=True)
    if len(chunks) != 256 or any(not chunk.endswith(b"\n") for chunk in chunks):
        raise GenerationInvalid("TAPE_ROW_COUNT_OR_LF")
    rows = []
    for tick, chunk in enumerate(chunks):
        try:
            row = json.loads(chunk[:-1].decode("utf-8", errors="strict"),
                             object_pairs_hook=_unique_pairs,
                             parse_constant=lambda _: (_ for _ in ()).throw(ValueError("constant")))
        except (UnicodeError, json.JSONDecodeError, ValueError) as exc:
            if isinstance(exc, GenerationInvalid):
                raise
            raise GenerationInvalid("INVALID_JSON") from exc
        row = validate_row(row)
        if row["tick"] != tick or _json_line(row) != chunk:
            raise GenerationInvalid("NONCANONICAL_ROW")
        rows.append(row)
    return tuple(rows)


@dataclass(frozen=True)
class Record:
    tick: int
    group: int
    intensity: int
    key: str
    recipe_index: int | None = None
    background: bool = False


@dataclass(frozen=True)
class Episode:
    tape: bytes
    tape_sha256: str
    sidecar: Mapping[str, object]


def episode_id(master: int, family: int, episode_index: int) -> str:
    return f"{addressed(master, family, episode_index, 7, 0):016x}"


def _family_recipe(f: int, g: int, start: int, master: int, slot: int,
                   decoy: bool = False):
    records: list[tuple[int, int, int]] = []  # offset, group, intensity
    if f == 0:
        vals = (200, 280, 360, 440)
        vals = tuple(reversed(vals)) if decoy else vals
        records = [(o, g, v) for o, v in zip((0, 2, 4, 6), vals)]
    elif f == 1:
        vals = tuple(160 + 40 * bounded(master, f, slot, 2, i, 3)[0] for i in range(4))
        offsets = (0, 11, 22, 32) if decoy else (0, 5, 10, 15)
        records = [(o, g, v) for o, v in zip(offsets, vals)]
    elif f == 2:
        gap = 32 + bounded(master, f, slot, 2, 0, 65)[0]
        vals = (200, 280, 360, 440, 520)
        if decoy:
            vals = (360, 440, 520, 200, 280)
        records = [(o, g, v) for o, v in zip((0, 4, 8, 9 + gap, 11 + gap), vals)]
    elif f == 3:
        vals = (200, 600, 600, 200, 800) if decoy else (600, 200, 200, 600, 800)
        records = [(o, g, v) for o, v in zip((0, 2, 4, 6, 8), vals)]
    elif f == 4:
        # record index remains stable across pair members for the shared mask.
        if not decoy:
            placements = ((0, g), (0, g), (0, g), (1, (g+1)%16),
                          (1, (g+2)%16), (2, (g+3)%16), (2, (g+4)%16), (3, (g+5)%16))
        else:
            placements = ((0, g), (0, g), (0, (g+5)%16), (1, (g+1)%16),
                          (1, (g+2)%16), (2, (g+3)%16), (2, (g+4)%16), (3, g))
        vals = (600, 600, 600, 500, 700, 800, 900, 600)
        records = [(o, gr, v) for (o, gr), v in zip(placements, vals)]
    elif f == 5:
        vals = (400, 420, 440, 460, 480, 500)
        offsets = (0, 0, 5, 5, 10, 10) if decoy else (0, 0, 1, 1, 2, 2)
        records = [(o, g, v) for o, v in zip(offsets, vals)]
    elif f == 6:
        vals = (500, 600, 700, 800, 500, 600, 700, 800)
        offsets = (0, 0, 1, 1, 2, 2, 3, 3)
        if not decoy:
            groups = ((g+1)%16, (g+2)%16, g, g, (g+3)%16, (g+4)%16, (g+5)%16, (g+6)%16)
        else:
            groups = ((g+1)%16, (g+2)%16, g, (g+6)%16, (g+3)%16, (g+4)%16, (g+5)%16, g)
        records = [(o, gr, v) for o, gr, v in zip(offsets, groups, vals)]
    else:
        raise GenerationInvalid("INVALID_FAMILY")
    return [(start + o, gr, v) for o, gr, v in records]


def _witness(rows: Sequence[Mapping[str, object]], family: int, group: int) -> int | None:
    active = [(r["tick"], r["group_intensity_milli"][group], r["group_count"][group])
              for r in rows if r["group_count"][group] > 0]
    for t, row in enumerate(rows):
        x, c = row["group_intensity_milli"][group], row["group_count"][group]
        prior = [(at, val, count) for at, val, count in active if at < t]
        if family == 0 and len(prior) >= 3:
            vals = [v for _, v, _ in prior[-3:]] + [x]
            if c and len(prior) >= 3 and all(a < b for a, b in zip(vals, vals[1:])) and vals[-1]-vals[0] >= 240:
                return t
        elif family == 1:
            window = [r for r in rows[max(0, t-15):t+1] if r["group_count"][group] > 0]
            if len(window) >= 4 and sum(v // 80 for v in (r["group_intensity_milli"][group] for r in window)) >= 8:
                return t
        elif family == 2:
            # Baseline is the first three active rows; require 32..96 idle ticks,
            # then two sufficiently strong return rows within 80 intensity.
            if c:
                before = [(at, val) for at, val, _ in active if at < t]
                if len(before) >= 4:
                    baseline = before[-4:-1]
                    first_return = before[-1]
                    idle_gap = first_return[0] - baseline[-1][0] - 1
                    med = sorted(v for _, v in baseline)[1]
                    if (32 <= idle_gap <= 96 and first_return[1] >= med+160
                            and x >= med+160 and abs(first_return[1]-x) <= 80):
                        return t
        elif family == 3 and c and x >= 700 and len(prior) >= 3:
            med = sorted(v for _, v, _ in prior[-3:])[1]
            if x - med >= 300:
                return t
        elif family == 4 and c >= 3 and 1800 <= x <= 2160:
            return t
        elif family == 5 and c:
            for j in range(len(prior)-1, -1, -1):
                at, val, _ = prior[j]
                idle_before_first = at - (prior[j-1][0] if j else -1) - 1
                if (1 <= t-at <= 4 and idle_before_first >= 5 and x >= 400
                        and val >= 400 and abs(x-val) <= 100):
                    return t
        elif family == 6 and c >= 2 and x >= 1400:
            return t
    return None


def _make_rows(events: Sequence[Record]) -> tuple[dict, ...]:
    by_tick: list[list[Record]] = [[] for _ in range(256)]
    keys = set()
    for e in events:
        if not 0 <= e.tick < 256 or not 0 <= e.group < 16 or not 0 <= e.intensity <= 1000:
            raise GenerationInvalid("INVALID_RECORD")
        if e.key in keys:
            raise GenerationInvalid("OPAQUE_KEY_COLLISION")
        keys.add(e.key)
        by_tick[e.tick].append(e)
    rows = []
    last_observed = -1
    for t, scheduled in enumerate(by_tick):
        if len(scheduled) > 4:
            raise GenerationInvalid("CAPACITY_OVERFLOW")
        scheduled.sort(key=lambda e: e.key)
        counts, sums = [0]*16, [0]*16
        for event in scheduled:
            counts[event.group] += 1
            sums[event.group] += event.intensity
        received = len(scheduled)
        elapsed = min(256, t-last_observed) if received else min(256, t-last_observed)
        if received:
            last_observed = t
        rows.append({"schema": SCHEMA, "tick": t, "elapsed_ticks": elapsed,
                     "missing_count": 0, "coverage_milli": 1000,
                     "group_intensity_milli": sums, "group_count": counts})
    return tuple(rows)


def _drop_mask(family: int, target: Sequence[Record], decoy: Sequence[Record],
               group: int, master: int, recipe_slot: int) -> tuple[int, ...]:
    n = len(target)
    target_sorted = sorted(target, key=lambda e: e.key)
    decoy_sorted = sorted(decoy, key=lambda e: e.key)
    if [e.key for e in target_sorted] != [e.key for e in decoy_sorted]:
        raise GenerationInvalid("PAIR_KEY_MISMATCH")
    limit = 3 if family == 5 else int(0.30*n)
    valid = []
    for mask in range(1 << n):
        if mask.bit_count() > limit:
            continue
        if family == 5 and any((mask >> i & 1) and (mask >> j & 1)
                               for i, a in enumerate(target_sorted)
                               for j, b in enumerate(target_sorted)
                               if i < j and a.tick == b.tick):
            continue
        dropped_t = [e for i, e in enumerate(target_sorted) if mask >> i & 1]
        dropped_d = [e for i, e in enumerate(decoy_sorted) if mask >> i & 1]
        tr = [e for i, e in enumerate(target_sorted) if not mask >> i & 1]
        dr = [e for i, e in enumerate(decoy_sorted) if not mask >> i & 1]
        try:
            tw = _witness(_make_rows(tr), family, group)
            dw = _witness(_make_rows(dr), family, group)
        except GenerationInvalid:
            continue
        if tw is None or dw is not None:
            continue
        if family in (4, 6):
            bytick = lambda xs: [sorted(e.intensity for e in xs if e.tick == t) for t in range(256)]
            if bytick(tr) != bytick(dr):
                continue
        if sorted(e.intensity for e in tr) != sorted(e.intensity for e in dr):
            continue
        hist_t = [(sum(e.group == g for e in tr), sum(e.intensity for e in tr if e.group == g)) for g in range(16)]
        hist_d = [(sum(e.group == g for e in dr), sum(e.intensity for e in dr if e.group == g)) for g in range(16)]
        if hist_t != hist_d or len(dropped_t) != len(dropped_d):
            continue
        missing_t = sorted(sum(e.tick == t for e in dropped_t) for t in range(256))
        missing_d = sorted(sum(e.tick == t for e in dropped_d) for t in range(256))
        if missing_t != missing_d:
            continue
        valid.append(mask)
    if not valid:
        raise GenerationInvalid("NO_VALID_DROP_MASK")
    rank = bounded(master, family, recipe_slot, 4, 0, len(valid))[0]
    return tuple(i for i in range(n) if valid[rank] >> i & 1)


def _pair_background(master: int, family: int, slot: int, group: int | None,
                     occupied: set[int]) -> list[Record]:
    result = []
    for tick in range(256):
        if tick in occupied:
            continue
        if bounded(master, family, slot, 5, 4*tick, 64)[0] != 0:
            continue
        q = bounded(master, family, slot, 5, 4*tick+1, 16 if group is None else 15)[0]
        gr = q if group is None or q < group else q+1
        intensity = bounded(master, family, slot, 5, 4*tick+2, 80)[0]
        key = f"{addressed(master, family, slot, 5, 4*tick+3):016x}"
        result.append(Record(tick, gr, intensity, key, None, True))
    return result


def _build_episode(master: int, split: str, family: int, episode_index: int,
                   recipe_slot: int | None = None, pair_id: str | None = None) -> Episode:
    if not isinstance(split, str) or not split or re.fullmatch(r"[A-Za-z0-9._-]+", split) is None:
        raise GenerationInvalid("INVALID_SPLIT_NAMESPACE")
    if type(family) is not int or not 0 <= family < 7 or type(episode_index) is not int or not 0 <= episode_index < 64:
        raise GenerationInvalid("INVALID_EPISODE_ADDRESS")
    role = "positive" if episode_index < 16 else "paired_decoy" if episode_index < 32 else "background_negative"
    slot = episode_index if recipe_slot is None else recipe_slot
    eid = episode_id(master, family, episode_index)
    g = start = None
    truth = None
    if role != "background_negative":
        g = bounded(master, family, slot, 1, 0, 16)[0]
        lo, hi = START_BOUNDS[family]
        start = lo + bounded(master, family, slot, 1, 1, hi-lo+1)[0]
    recipes: list[Record] = []
    dropped_indices: tuple[int, ...] = ()
    background: list[Record]
    if role == "background_negative":
        background = _pair_background(master, family, slot, None, set())
        events = background
    else:
        raw = _family_recipe(family, g, start, master, slot, decoy=(role == "paired_decoy"))
        recipe_keys = [f"{addressed(master, family, slot, 3, k):016x}" for k in range(len(raw))]
        if len(set(recipe_keys)) != len(recipe_keys):
            raise GenerationInvalid("OPAQUE_KEY_COLLISION")
        recipes = [Record(t, gr, val, recipe_keys[i], i) for i, (t, gr, val) in enumerate(raw)]
        partner_raw = _family_recipe(family, g, start, master, slot,
                                     decoy=(role == "positive"))
        occupied = {r.tick for r in recipes} | {t for t, _, _ in partner_raw}
        background = _pair_background(master, family, slot, g, occupied)
        events = recipes + background
        # Capacity and opaque-key uniqueness apply to the scheduled tape before
        # masking; dropped records do not make an over-capacity schedule valid.
        _make_rows(events)
        if role == "positive":
            # Pair decoy uses same shared key namespace (recipe slot), with its own schedule.
            decoy_raw = _family_recipe(family, g, start, master, slot, decoy=True)
            decoy = [Record(t, gr, val, recipe_keys[i], i) for i, (t, gr, val) in enumerate(decoy_raw)]
            dropped_indices = _drop_mask(family, recipes, decoy, g, master, slot)
            drop_set = set(dropped_indices)
            events = [e for i, e in enumerate(sorted(recipes, key=lambda e:e.key)) if i not in drop_set] + background
        elif role == "paired_decoy":
            # Decoy receives the same mask determined from its pair's target schedule.
            target_raw = _family_recipe(family, g, start, master, slot, decoy=False)
            target = [Record(t, gr, val, recipe_keys[i], i) for i, (t, gr, val) in enumerate(target_raw)]
            dropped_indices = _drop_mask(family, target, recipes, g, master, slot)
            drop_set = set(dropped_indices)
            events = [e for i, e in enumerate(sorted(recipes, key=lambda e:e.key)) if i not in drop_set] + background
        rows = list(_make_rows(events))
        scheduled_by_tick = [sum(e.tick == t for e in recipes) + sum(e.tick == t for e in background)
                             for t in range(256)]
        dropped_by_tick = [sum(recipes[i].tick == t for i in dropped_indices) for t in range(256)]
        received_by_tick = [scheduled_by_tick[t]-dropped_by_tick[t] for t in range(256)]
        for t in range(256):
            rows[t]["missing_count"] = dropped_by_tick[t]
            rows[t]["coverage_milli"] = 1000 if scheduled_by_tick[t] == 0 else (1000*received_by_tick[t]) // scheduled_by_tick[t]
        if role == "positive":
            witness = _witness(rows, family, g)
            if witness is None:
                raise GenerationInvalid("TARGET_NO_WITNESS")
            truth = {"target_id": f"target-{eid}", "target_group": g,
                     "first_sufficient_tick": witness, "deadline_tick": witness + (15,15,15,1,3,15,3)[family]}
        elif _witness(rows, family, g) is not None:
            raise GenerationInvalid("DECOY_HAS_WITNESS")
    if len({e.key for e in events}) != len(events):
        raise GenerationInvalid("OPAQUE_KEY_COLLISION")
    rows = list(_make_rows(events)) if role == "background_negative" else rows
    tape = b"".join(_json_line(validate_row(row)) for row in rows)
    # Round-trip catches invalid types, field drift and noncanonical bytes.
    decode_tape(tape)
    group_totals = [[sum(e.group == group for e in events),
                     sum(e.intensity for e in events if e.group == group)] for group in range(16)]
    tick_multisets = [sorted(e.intensity for e in events if e.tick == tick) for tick in range(256)]
    sidecar = {"split_namespace": split, "episode_id": eid,
               "family_index": family, "episode_index": episode_index,
               "role": role, "pair_id": pair_id, "candidate_group": g,
               "recipe_slot": slot, "start_tick": start,
               "dropped_recipe_indices": list(dropped_indices),
               "scheduled_recipe_records": len(recipes),
               "received_recipe_records": len(recipes)-len(dropped_indices),
               "scheduled_background_records": len(background),
               "background_fingerprint": hashlib.sha256(
                   "\n".join(f"{e.tick}:{e.group}:{e.intensity}:{e.key}" for e in sorted(background,key=lambda x:(x.tick,x.key))).encode("ascii")
               ).hexdigest(),
               "audit": {"group_totals": group_totals,
                         "tick_intensity_multisets": tick_multisets,
                         "sorted_intensities": sorted(e.intensity for e in events),
                         "sorted_missing_counts": sorted(row["missing_count"] for row in rows)},
               "target": truth}
    return Episode(tape, hashlib.sha256(tape).hexdigest(), sidecar)


def generate_episode(master: int, split_namespace: str, family_index: int,
                     episode_index: int) -> Episode:
    """Generate one address. For paired roles, pair-local mask construction is deterministic."""
    if type(master) is not int or not 0 <= master <= MASK64:
        raise GenerationInvalid("INVALID_MASTER_SEED")
    if type(family_index) is not int or not 0 <= family_index < 7 or type(episode_index) is not int or not 0 <= episode_index < 64:
        raise GenerationInvalid("INVALID_EPISODE_ADDRESS")
    recipe_slot = episode_index if episode_index < 16 or episode_index >= 32 else episode_index-16
    pair_id = (f"{split_namespace}:f{family_index:02d}:pair{episode_index%16:02d}" if episode_index < 32 else None)
    return _build_episode(master, split_namespace, family_index, episode_index, recipe_slot, pair_id)


def generate_dev_split(master: int = DEV_MASTER, split_namespace: str = "DEVELOPMENT") -> tuple[Episode, ...]:
    episodes = []
    ids = set()
    for family in range(7):
        for index in range(64):
            try:
                item = generate_episode(master, split_namespace, family, index)
            except GenerationInvalid as exc:
                raise GenerationInvalid(
                    f"GENERATION_INVALID family_index={family} episode_index={index} reason={exc}"
                ) from exc
            key = (split_namespace, item.sidecar["episode_id"])
            if key in ids:
                raise GenerationInvalid("EPISODE_ID_COLLISION")
            ids.add(key)
            episodes.append(item)
    return tuple(episodes)


def build_sidecar_index(split_namespace: str, sidecars: Iterable[Mapping[str, object]]) -> dict:
    if not isinstance(split_namespace, str) or re.fullmatch(r"[A-Za-z0-9._-]+", split_namespace) is None:
        raise GenerationInvalid("IDENTITY_JOIN_INVALID")
    result = {}
    for record in sidecars:
        if record.get("split_namespace") != split_namespace:
            raise GenerationInvalid("IDENTITY_JOIN_INVALID")
        eid = record.get("episode_id")
        if type(eid) is not str or re.fullmatch(r"[0-9a-f]{16}", eid) is None:
            raise GenerationInvalid("IDENTITY_JOIN_INVALID")
        key = (split_namespace, eid)
        if key in result:
            raise GenerationInvalid("IDENTITY_JOIN_INVALID")
        fam, idx = record.get("family_index"), record.get("episode_index")
        if type(fam) is not int or not 0 <= fam < 7 or type(idx) is not int or not 0 <= idx < 64:
            raise GenerationInvalid("IDENTITY_JOIN_INVALID")
        result[key] = dict(record)
    return result


def join_sidecar(index: Mapping, split_namespace: str, eid: str,
                 expected_address: tuple[int, int]) -> Mapping[str, object]:
    record = index.get((split_namespace, eid))
    if record is None or (record["family_index"], record["episode_index"]) != expected_address:
        raise GenerationInvalid("IDENTITY_JOIN_INVALID")
    return record


def evaluate_episode(tape: bytes, sidecar: Mapping[str, object]) -> dict:
    """Recompute prefix truth from visible bytes plus evaluator-only identity metadata."""
    rows = decode_tape(tape)
    family = sidecar.get("family_index")
    episode_index = sidecar.get("episode_index")
    split = sidecar.get("split_namespace")
    eid = sidecar.get("episode_id")
    role = sidecar.get("role")
    group = sidecar.get("candidate_group")
    if (not isinstance(split, str) or re.fullmatch(r"[A-Za-z0-9._-]+", split) is None
            or type(eid) is not str or re.fullmatch(r"[0-9a-f]{16}", eid) is None
            or type(family) is not int or not 0 <= family < 7
            or type(episode_index) is not int or not 0 <= episode_index < 64
            or role != ("positive" if episode_index < 16 else
                        "paired_decoy" if episode_index < 32 else "background_negative")
            or role not in (
            "positive", "paired_decoy", "background_negative")):
        raise GenerationInvalid("EVALUATOR_SIDECAR_INVALID")
    if role == "background_negative":
        if group is not None:
            raise GenerationInvalid("EVALUATOR_SIDECAR_INVALID")
    elif type(group) is not int or not 0 <= group < 16:
        raise GenerationInvalid("EVALUATOR_SIDECAR_INVALID")
    witness = None if group is None else _witness(rows, family, group)
    target = sidecar.get("target")
    if role == "positive":
        expected_deadline = witness + (15, 15, 15, 1, 3, 15, 3)[family] if witness is not None else None
        if (witness is None or type(target) is not dict
                or target.get("target_id") != "target-" + eid
                or type(target.get("target_group")) is not int
                or target.get("target_group") != group
                or type(target.get("first_sufficient_tick")) is not int
                or target.get("first_sufficient_tick") != witness
                or type(target.get("deadline_tick")) is not int
                or target.get("deadline_tick") != expected_deadline):
            raise GenerationInvalid("EVALUATOR_TARGET_MISMATCH")
        truth = {"episode_id": sidecar.get("episode_id"), "family_index": family,
                 "role": role, "target_id": target["target_id"], "target_group": group,
                 "first_sufficient_tick": witness, "deadline_tick": target["deadline_tick"]}
    else:
        if witness is not None or target is not None:
            raise GenerationInvalid("EVALUATOR_NEGATIVE_WITNESS")
        truth = {"episode_id": sidecar.get("episode_id"), "family_index": family,
                 "role": role, "target": None}
    return truth


class QuotaLedger:
    def __init__(self, quota: int = 8):
        if type(quota) is not int or quota < 0:
            raise ValueError("quota")
        self.quota = quota
        self.requested = self.delivered = self.denied = 0
        self.history = []

    def apply(self, action: object, tick: int) -> dict:
        if action is None or action == "SKIP":
            result = {"tick": tick, "requested_group": None, "status": "SKIP"}
        elif type(action) is int and 0 <= action < 16:
            self.requested += 1
            if self.delivered < self.quota:
                self.delivered += 1
                status = "DELIVERED"
            else:
                self.denied += 1
                status = "DENIED_QUOTA"
            result = {"tick": tick, "requested_group": action, "status": status}
        else:
            raise ValueError("action must be SKIP/None or group integer 0..15")
        self.history.append(result)
        return result

    def snapshot(self):
        return {"requested": self.requested, "delivered": self.delivered,
                "denied": self.denied, "remaining": self.quota-self.delivered}


def replay_two(tape: bytes, consumers: Sequence[Callable[[bytes], object]], quota: int = 8) -> dict:
    """Drive two stateless callback endpoints one row at a time; callbacks get only row bytes."""
    if len(consumers) != 2:
        raise ValueError("exactly two mechanics consumers required")
    decode_tape(tape)
    rows = tape.splitlines(keepends=True)
    ledgers = [QuotaLedger(quota), QuotaLedger(quota)]
    consumed = [[], []]
    action_history = [[], []]
    for tick, raw in enumerate(rows):
        for i, consumer in enumerate(consumers):
            consumed[i].append(raw)
            action = consumer(raw)
            action_history[i].append(ledgers[i].apply(action, tick))
    return {"input_sha256": hashlib.sha256(tape).hexdigest(),
            "consumed_sha256": [hashlib.sha256(b"".join(x)).hexdigest() for x in consumed],
            "byte_identical": consumed[0] == consumed[1],
            "action_histories": action_history,
            "ledgers": [ledger.snapshot() for ledger in ledgers]}


def replay_population(episodes: Sequence[Episode],
                     consumer_factories: Sequence[Callable[[], Callable[[bytes], object]]],
                     quota: int = 8) -> list[dict]:
    """Replay episodes with fresh policy callbacks and quota ledgers at every boundary."""
    if len(consumer_factories) != 2:
        raise ValueError("exactly two consumer factories required")
    results = []
    for episode in episodes:
        callbacks = [factory() for factory in consumer_factories]
        results.append(replay_two(episode.tape, callbacks, quota))
    return results


def score_episode(actions: Sequence[object], truth: Mapping[str, object], quota: int = 8) -> dict:
    """Score a scripted S20 action trace against evaluator-only truth."""
    if len(actions) != 256:
        raise ValueError("one action per tick required")
    target = truth.get("target")
    target = target if type(target) is dict else None
    ledger = QuotaLedger(quota)
    first_qualifying = False
    delivered_hits = set()
    requested_hits = set()
    late_target_ids = set()
    false_requests = premature = duplicate = wrong_group = 0
    for tick, action in enumerate(actions):
        result = ledger.apply(action, tick)
        group = result["requested_group"]
        if group is None:
            continue
        qualifying = (target is not None and group == target["target_group"]
                      and target["first_sufficient_tick"] <= tick <= target["deadline_tick"])
        is_first = qualifying and not first_qualifying
        if qualifying:
            requested_hits.add(target["target_id"])
            if not first_qualifying:
                first_qualifying = True
        elif target is not None and group == target["target_group"] and tick < target["first_sufficient_tick"]:
            premature += 1
        elif target is not None and group != target["target_group"]:
            wrong_group += 1
        if not is_first:
            false_requests += 1
        if result["status"] == "DELIVERED" and is_first:
            delivered_hits.add(target["target_id"])
        elif result["status"] == "DELIVERED" and target is not None and group == target["target_group"] and tick > target["deadline_tick"]:
            late_target_ids.add(target["target_id"])
        if qualifying and not is_first:
            duplicate += 1
    metrics = ledger.snapshot()
    metrics.update({"requested_target_hits": len(requested_hits),
                    "on_time_delivered_targets": len(delivered_hits),
                    "late_targets": len(late_target_ids),
                    "missed_targets": (1 if target is not None else 0)-len(delivered_hits),
                    "false_requests": false_requests,
                    "false_deliveries": ledger.delivered-len(delivered_hits),
                    "premature_requests": premature,
                    "duplicate_requests": duplicate,
                    "wrong_group_requests": wrong_group})
    if metrics["requested"] != metrics["delivered"] + metrics["denied"]:
        raise GenerationInvalid("METRIC_REQUEST_CONSERVATION")
    if metrics["false_deliveries"] != metrics["delivered"]-metrics["on_time_delivered_targets"]:
        raise GenerationInvalid("METRIC_FALSE_DELIVERY_CONSERVATION")
    return metrics


def score_population(episodes: Sequence[Episode], action_histories: Sequence[Sequence[object]],
                     quota: int = 8) -> dict:
    if len(episodes) != len(action_histories):
        raise ValueError("episode/action population mismatch")
    scored = [score_episode(actions, {"target": ep.sidecar.get("target")}, quota)
              for ep, actions in zip(episodes, action_histories)]
    family_scores = {}
    for family in range(7):
        population = [(ep, row) for ep, row in zip(episodes, scored)
                      if ep.sidecar["family_index"] == family]
        positives = sum(ep.sidecar["role"] == "positive" for ep, _ in population)
        hits = sum(row["on_time_delivered_targets"] for ep, row in population)
        family_scores[FAMILY_NAMES[family]] = {"positives": positives, "hits": hits,
                                               "recall": hits/positives if positives else 0.0}
    opportunities = len(episodes)*256
    delivered = sum(row["delivered"] for row in scored)
    false_requests = sum(row["false_requests"] for row in scored)
    macro_recall = sum(v["recall"] for v in family_scores.values())/7
    route_fraction = delivered/opportunities if opportunities else 0.0
    fpr = 1000*false_requests/opportunities if opportunities else 0.0
    return {"episodes": len(episodes), "opportunities": opportunities,
            "requested": sum(row["requested"] for row in scored),
            "delivered": delivered,
            "denied": sum(row["denied"] for row in scored),
            "on_time_delivered_targets": sum(row["on_time_delivered_targets"] for row in scored),
            "false_requests": false_requests,
            "false_deliveries": sum(row["false_deliveries"] for row in scored),
            "macro_recall": macro_recall, "route_fraction": route_fraction,
            "false_requests_per_1000": fpr,
            "development_objective": macro_recall-0.25*route_fraction-0.10*min(fpr/1000, 1),
            "family_scores": family_scores, "episode_scores": scored}


def presentation_order(master: int) -> tuple[tuple[int, int], ...]:
    addresses = [(f, e) for f in range(7) for e in range(64)]
    for i in range(447, 0, -1):
        j = bounded(master, 255, 0, 7, 447-i, i+1)[0]
        addresses[i], addresses[j] = addresses[j], addresses[i]
    return tuple(addresses)
