"""LAB-002 S40 Code-32 baseline implementation.

S40 scope only: fixed Code-32 on the frozen DEVELOPMENT corpus.  The
contestant child receives one canonical observation row at a time and never
receives evaluator truth, quota state, split metadata, or filesystem handles.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
from typing import Mapping, Sequence

import lab002_synthetic_isolation as _isolation
from lab002_synthetic_isolation import (
    IsolatedRunner,
    _ChildProcess,
    _clear_private_state,
)
from lab002_synthetic_s20 import decode_tape, score_episode


CODE_GRID = (
    (125, 250),
    (64, 128),
    (750, 875),
    (16, 32),
    (1024, 2048),
)
CODE_TUPLES = tuple(itertools.product(*CODE_GRID))
OPPORTUNITIES = 448 * 256
EXPECTED_ROLES = {"positive": 112, "paired_decoy": 112, "background_negative": 224}


class S40Invalid(ValueError):
    pass


@dataclass(frozen=True)
class CodeConfig:
    index: int
    alpha: int
    kappa: int
    lambda_milli: int
    repeat_weight: int
    theta: int

    @property
    def values(self) -> tuple[int, int, int, int, int]:
        return (self.alpha, self.kappa, self.lambda_milli,
                self.repeat_weight, self.theta)


@dataclass(frozen=True)
class LoadedEpisode:
    ordinal: int
    tape: bytes
    tape_sha256: str
    sidecar: Mapping[str, object]


def code_configs() -> tuple[CodeConfig, ...]:
    if len(CODE_TUPLES) != 32:
        raise S40Invalid("CODE_GRID_NOT_32")
    return tuple(CodeConfig(i, *values) for i, values in enumerate(CODE_TUPLES))


def _clip(value: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, value))


class CodePolicy:
    """Trusted reference implementation of the frozen Code-32 equations."""

    def __init__(self, config: CodeConfig):
        self.config = config
        self.m = [0] * 16
        self.c = [0] * 16
        self.a = [0] * 16
        self.d = [0] * 16
        self.prior_nonzero = 0

    def consume(self, row: Mapping[str, object]) -> int | str:
        counts = row["group_count"]
        intensities = row["group_intensity_milli"]
        if (not isinstance(counts, list) or not isinstance(intensities, list)
                or len(counts) != 16 or len(intensities) != 16):
            raise S40Invalid("WIRE_VECTOR_SHAPE")
        scores = [0] * 16
        next_nonzero = 0
        for group in range(16):
            x = intensities[group]
            count = counts[group]
            if type(x) is not int or type(count) is not int:
                raise S40Invalid("WIRE_INTEGER_TYPE")
            old_m = self.m[group]
            self.m[group] = _clip(
                old_m + (self.config.alpha * (x - old_m)) // 1000, 0, 4000
            )
            u = max(0, abs(x - old_m) - self.config.kappa)
            self.c[group] = _clip(max(0, self.c[group] + u - self.config.kappa),
                                  0, 4095)
            self.a[group] = _clip(
                (self.config.lambda_milli * self.a[group]) // 1000 + u + self.c[group],
                0, 8191,
            )
            repeat = count if self.prior_nonzero & (1 << group) else 0
            self.d[group] = _clip((7 * self.d[group]) // 8 + repeat, 0, 255)
            scores[group] = (
                self.a[group] + self.c[group] // 2
                - self.config.repeat_weight * self.d[group]
            )
            if count > 0:
                next_nonzero |= 1 << group
        self.prior_nonzero = next_nonzero
        best = max(scores)
        if best < self.config.theta:
            return "SKIP"
        return scores.index(best)


def consumer_source(config: CodeConfig) -> str:
    """Return self-contained stdlib-only child code for one frozen tuple."""
    alpha, kappa, lam, repeat_weight, theta = config.values
    return f"""import json
_ALPHA={alpha}
_KAPPA={kappa}
_LAMBDA={lam}
_REPEAT_WEIGHT={repeat_weight}
_THETA={theta}
_m=[0]*16
_c=[0]*16
_a=[0]*16
_d=[0]*16
_prior_nonzero=0

def _clip(v,lo,hi):
    return max(lo,min(hi,v))

def consume(row_bytes):
    global _prior_nonzero
    row=json.loads(row_bytes)
    counts=row["group_count"]
    intensities=row["group_intensity_milli"]
    scores=[0]*16
    next_nonzero=0
    for g in range(16):
        x=intensities[g]
        count=counts[g]
        old_m=_m[g]
        _m[g]=_clip(old_m+(_ALPHA*(x-old_m))//1000,0,4000)
        u=max(0,abs(x-old_m)-_KAPPA)
        _c[g]=_clip(max(0,_c[g]+u-_KAPPA),0,4095)
        _a[g]=_clip((_LAMBDA*_a[g])//1000+u+_c[g],0,8191)
        repeat=count if (_prior_nonzero & (1<<g)) else 0
        _d[g]=_clip((7*_d[g])//8+repeat,0,255)
        scores[g]=_a[g]+_c[g]//2-_REPEAT_WEIGHT*_d[g]
        if count>0:
            next_nonzero |= 1<<g
    _prior_nonzero=next_nonzero
    best=max(scores)
    return scores.index(best) if best>=_THETA else "SKIP"
"""


def encode_actions(actions: Sequence[int | str]) -> bytes:
    if len(actions) != 256:
        raise S40Invalid("ACTION_COUNT")
    out = bytearray()
    for action in actions:
        if action == "SKIP":
            out.append(255)
        elif type(action) is int and 0 <= action < 16:
            out.append(action)
        else:
            raise S40Invalid("ACTION_VALUE")
    return bytes(out)


class CodeRunnerPool:
    """Two isolated AppContainer lanes; every episode still gets a fresh child.

    The S20 supervisor sleeps 1 ms between pipe polls. S40 pins a busy-poll
    supervisor because that delay is not part of policy semantics and would
    dominate a 14,336-child DEV sweep. Child CPU/RSS limits, causal release,
    AppContainer identity, handle isolation, one-core affinity, and timeouts
    remain unchanged.
    """

    def __init__(self):
        self._old_sleep = _isolation.time.sleep
        _isolation.time.sleep = lambda _seconds: None
        try:
            self._owner = IsolatedRunner()
        except BaseException:
            _isolation.time.sleep = self._old_sleep
            raise

    @property
    def isolation_summary(self) -> dict:
        return {
            "mechanism": "Windows AppContainer low-integrity token",
            "appcontainer_sids": list(self._owner.sid_texts),
            "lanes": 2,
            "no_capabilities_granted": True,
            "inherited_handles": ["stdin", "stdout", "stderr"],
            "tape_or_truth_files_granted": False,
            "one_core_affinity_per_child": True,
            "supervisor_polling": "busy-poll; child semantics and limits unchanged",
        }

    def run_episode(self, lane: int, tape: bytes, source: str) -> tuple[list[int | str], dict]:
        if lane not in (0, 1):
            raise ValueError("lane must be 0 or 1")
        decode_tape(tape)
        rows = tape.splitlines(keepends=True)
        if len(rows) != 256:
            raise S40Invalid("TAPE_ROWS")
        path = self._owner.app_data[lane]
        _clear_private_state(path)
        child = None
        actions: list[int | str] = []
        consumed = bytearray()
        try:
            child = _ChildProcess(
                self._owner.sids[lane],
                self._owner.sid_texts[lane],
                self._owner.runtime,
                source,
                path,
            )
            for tick, row in enumerate(rows):
                action = child.release_and_receive(tick, row)
                if not (action == "SKIP" or (type(action) is int and 0 <= action < 16)):
                    raise S40Invalid("CHILD_ACTION")
                actions.append(action)
                consumed.extend(row)
            resources = child.finish()
            child.close()
            child = None
        finally:
            if child is not None:
                child.abort()
                child.close()
            _clear_private_state(path)
        if bytes(consumed) != tape:
            raise S40Invalid("CONSUMED_TAPE_MISMATCH")
        resources = dict(resources)
        resources["input_sha256"] = hashlib.sha256(tape).hexdigest()
        resources["consumed_sha256"] = hashlib.sha256(consumed).hexdigest()
        resources["lane"] = lane
        return actions, resources

    def close(self) -> None:
        try:
            self._owner.close()
        finally:
            _isolation.time.sleep = self._old_sleep

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()


class SingleCodeRunner(CodeRunnerPool):
    """Synthetic-smoke convenience wrapper over lane 0."""

    def run_episode(self, tape: bytes, source: str) -> tuple[list[int | str], dict]:
        return super().run_episode(0, tape, source)


def load_dev_corpus(root: Path) -> tuple[LoadedEpisode, ...]:
    base = root / "data/processed/lab002_s20_dev"
    observations = (base / "contestant/observations.jsonl").read_bytes()
    sidecar_bytes = (base / "evaluator/truth-sidecar.jsonl").read_bytes()
    manifest = json.loads((base / "contestant/manifest.json").read_bytes())
    sidecars = [json.loads(line) for line in sidecar_bytes.splitlines()]
    if len(sidecars) != 448 or len(manifest.get("episodes", [])) != 448:
        raise S40Invalid("CORPUS_EPISODE_COUNT")
    lines = observations.splitlines(keepends=True)
    if len(lines) != OPPORTUNITIES:
        raise S40Invalid("CORPUS_ROW_COUNT")
    episodes = []
    roles = {}
    for ordinal, (entry, sidecar) in enumerate(zip(manifest["episodes"], sidecars)):
        tape = b"".join(lines[ordinal * 256:(ordinal + 1) * 256])
        digest = hashlib.sha256(tape).hexdigest()
        if entry.get("presentation_ordinal") != ordinal or entry.get("ticks") != 256:
            raise S40Invalid("PRESENTATION_METADATA")
        if entry.get("bytes") != len(tape) or entry.get("sha256") != digest:
            raise S40Invalid("EPISODE_HASH")
        if sidecar.get("presentation_ordinal") != ordinal:
            raise S40Invalid("SIDECAR_PRESENTATION")
        role = sidecar.get("role")
        roles[role] = roles.get(role, 0) + 1
        episodes.append(LoadedEpisode(ordinal, tape, digest, sidecar))
    if roles != EXPECTED_ROLES:
        raise S40Invalid("ROLE_COUNTS")
    return tuple(episodes)


def aggregate_config(
    episodes: Sequence[LoadedEpisode],
    actions_by_episode: Sequence[Sequence[int | str]],
) -> dict:
    if len(episodes) != 448 or len(actions_by_episode) != 448:
        raise S40Invalid("POPULATION_SIZE")
    scored = [
        score_episode(actions, {"target": episode.sidecar.get("target")}, 8)
        for episode, actions in zip(episodes, actions_by_episode)
    ]
    family_rows = {}
    total_hits = 0
    for family in range(7):
        indices = [i for i, ep in enumerate(episodes)
                   if ep.sidecar.get("family_index") == family]
        positives = sum(episodes[i].sidecar.get("role") == "positive" for i in indices)
        hits = sum(scored[i]["on_time_delivered_targets"] for i in indices)
        if positives != 16:
            raise S40Invalid("FAMILY_POSITIVES")
        total_hits += hits
        family_rows[f"F{family+1}"] = {
            "positives": positives,
            "hits": hits,
            "recall_fraction": [hits, positives],
            "recall": hits / positives,
        }
    delivered = sum(row["delivered"] for row in scored)
    requested = sum(row["requested"] for row in scored)
    denied = sum(row["denied"] for row in scored)
    false_requests = sum(row["false_requests"] for row in scored)
    false_deliveries = sum(row["false_deliveries"] for row in scored)
    on_time = sum(row["on_time_delivered_targets"] for row in scored)
    if requested != delivered + denied:
        raise S40Invalid("REQUEST_CONSERVATION")
    if false_deliveries != delivered - on_time:
        raise S40Invalid("FALSE_DELIVERY_CONSERVATION")
    macro = Fraction(total_hits, 112)
    route = Fraction(delivered, OPPORTUNITIES)
    false_fraction = Fraction(false_requests, OPPORTUNITIES)
    objective = macro - Fraction(1, 4) * route - Fraction(1, 10) * min(
        false_fraction, Fraction(1, 1)
    )
    return {
        "episodes": 448,
        "opportunities": OPPORTUNITIES,
        "requested": requested,
        "delivered": delivered,
        "denied": denied,
        "on_time_delivered_targets": on_time,
        "false_requests": false_requests,
        "false_deliveries": false_deliveries,
        "macro_recall_fraction": [macro.numerator, macro.denominator],
        "macro_recall": float(macro),
        "route_fraction_exact": [route.numerator, route.denominator],
        "route_fraction": float(route),
        "false_requests_per_1000": float(Fraction(1000 * false_requests, OPPORTUNITIES)),
        "development_objective_exact": [objective.numerator, objective.denominator],
        "development_objective": float(objective),
        "family_scores": family_rows,
    }


def exact_fraction(row: Mapping[str, object], key: str) -> Fraction:
    numerator, denominator = row[key]
    return Fraction(numerator, denominator)


def select_winner(results: Sequence[Mapping[str, object]]) -> int:
    if len(results) != 32:
        raise S40Invalid("RESULT_COUNT")
    best_index = 0
    best = exact_fraction(results[0], "development_objective_exact")
    for index in range(1, 32):
        value = exact_fraction(results[index], "development_objective_exact")
        if value > best:
            best, best_index = value, index
    return best_index


def code_pareto_frontier(results: Sequence[Mapping[str, object]]) -> tuple[int, ...]:
    if len(results) != 32:
        raise S40Invalid("RESULT_COUNT")
    frontier = []
    for i, row in enumerate(results):
        ri = exact_fraction(row, "macro_recall_fraction")
        qi = exact_fraction(row, "route_fraction_exact")
        duplicate_lower = False
        dominated = False
        for j, other in enumerate(results):
            if i == j:
                continue
            rj = exact_fraction(other, "macro_recall_fraction")
            qj = exact_fraction(other, "route_fraction_exact")
            if rj == ri and qj == qi and j < i:
                duplicate_lower = True
                break
            if rj >= ri and qj <= qi and (rj > ri or qj < qi):
                dominated = True
                break
        if not duplicate_lower and not dominated:
            frontier.append(i)
    return tuple(frontier)
