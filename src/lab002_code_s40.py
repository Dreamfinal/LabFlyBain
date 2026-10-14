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
    """Return optimized self-contained child code for one frozen tuple.

    The parent has already fail-closed validated canonical wire bytes.  The
    child extracts only the two policy-visible vectors from those exact bytes,
    avoiding generic JSON import/decoding overhead while preserving CodePolicy
    algebra exactly.
    """
    alpha, kappa, lam, repeat_weight, theta = config.values
    return f"""_CM=b'"group_count":['
_IM=b'"group_intensity_milli":['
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

def consume(row_bytes):
    global _prior_nonzero
    cs=row_bytes.find(_CM)+15
    ce=row_bytes.find(b']',cs)
    xs=row_bytes.find(_IM,ce)+25
    xe=row_bytes.find(b']',xs)
    counts=row_bytes[cs:ce].split(b',')
    intensities=row_bytes[xs:xe].split(b',')
    m=_m; c=_c; a=_a; d=_d
    prior=_prior_nonzero
    next_nonzero=0
    best=-1000000000
    best_group=0
    for g in range(16):
        x=int(intensities[g])
        count=counts[g][0]-48
        old_m=m[g]
        mv=old_m+(_ALPHA*(x-old_m))//1000
        if mv<0: mv=0
        elif mv>4000: mv=4000
        m[g]=mv
        u=abs(x-old_m)-_KAPPA
        if u<0: u=0
        cv=c[g]+u-_KAPPA
        if cv<0: cv=0
        elif cv>4095: cv=4095
        c[g]=cv
        av=(_LAMBDA*a[g])//1000+u+cv
        if av<0: av=0
        elif av>8191: av=8191
        a[g]=av
        repeat=count if (prior & (1<<g)) else 0
        dv=(7*d[g])//8+repeat
        if dv<0: dv=0
        elif dv>255: dv=255
        d[g]=dv
        score=av+cv//2-_REPEAT_WEIGHT*dv
        if score>best:
            best=score
            best_group=g
        if count>0:
            next_nonzero |= 1<<g
    _prior_nonzero=next_nonzero
    return best_group if best>=_THETA else "SKIP"
"""


def _s40_bootstrap(consumer_source: str) -> str:
    """S40-local child wrapper with delimiter-safe low-overhead framing."""
    source_literal = repr(consumer_source)
    routes = repr(tuple(f"R{group:02d}".encode("ascii") for group in range(16)))
    return (
        "import sys\n"
        f"_ns={{}}; exec(compile({source_literal}, '<consumer>', 'exec'), _ns, _ns)\n"
        "_fn=_ns.get('consume')\n"
        "if not callable(_fn): raise SystemExit(71)\n"
        f"_routes={routes}\n"
        "for _line in sys.stdin.buffer:\n"
        " _nonce=_line[:32]; _tick=_line[33:36]; _row=_line[37:-1]\n"
        " _action=_fn(_row)\n"
        " if _action is None or _action=='SKIP': _encoded=b'S'\n"
        " elif type(_action) is int and 0<=_action<16: _encoded=_routes[_action]\n"
        " else: _encoded=b'X'\n"
        " _out=_nonce+b'\\t'+_tick+b'\\t'+_encoded+b'\\n'\n"
        " sys.stdout.buffer.write(_out)\n"
    )


def _decode_s40_action(action_bytes: bytes) -> int | str:
    if action_bytes == b"S":
        return "SKIP"
    if len(action_bytes) == 3 and action_bytes[:1] == b"R":
        digits = action_bytes[1:]
        if all(48 <= byte <= 57 for byte in digits):
            group = int(digits)
            if 0 <= group < 16:
                return group
    return "INVALID_ACTION"


class S40ChildProcess(_ChildProcess):
    """Inherited AppContainer process with S40-safe action response decoding."""

    def _read_response(self, tick: int, nonce: str) -> object:
        deadline = _isolation.time.perf_counter() + _isolation.TICK_TIMEOUT_SECONDS
        while True:
            self._sample()
            self._drain_stderr()
            available = _isolation._pipe_peek(self.parent_out)
            if available < 0:
                self._drain_stderr()
                code = _isolation.W.DWORD()
                _isolation._kernel.GetExitCodeProcess(
                    _isolation._HANDLE(self.process), _isolation.C.byref(code)
                )
                detail = bytes(self.stderr).decode("utf-8", "replace")[-1000:]
                raise _isolation.ChildFailure(
                    f"CHILD_EXITED_BEFORE_ACTION_TICK_{tick}:exit={code.value}:"
                    f"stderr={detail}"
                )
            if available:
                self.stdout_buffer.extend(
                    _isolation._read_available(self.parent_out, min(available, 65537))
                )
                if len(self.stdout_buffer) > 65536:
                    raise _isolation.ChildFailure("CHILD_RESPONSE_TOO_LARGE")
                newline = self.stdout_buffer.find(b"\n")
                if newline >= 0:
                    line = bytes(self.stdout_buffer[:newline])
                    extra = bytes(self.stdout_buffer[newline + 1:])
                    self.stdout_buffer.clear()
                    if extra:
                        raise _isolation.ChildFailure("CHILD_EXTRA_OR_EARLY_RESPONSE")
                    try:
                        response_nonce, response_tick, action_bytes = line.split(b"\t", 2)
                        response_tick = int(response_tick)
                        response_action = _decode_s40_action(action_bytes)
                    except (UnicodeDecodeError, ValueError) as exc:
                        raise _isolation.ChildFailure("CHILD_RESPONSE_MALFORMED") from exc
                    if response_nonce.decode("ascii", "replace") != nonce or response_tick != tick:
                        raise _isolation.ChildFailure("CHILD_RESPONSE_DESYNCHRONIZED")
                    return response_action
            if (_isolation._kernel.WaitForSingleObject(
                    _isolation._HANDLE(self.process), 0) == _isolation._WAIT_OBJECT_0):
                raise _isolation.ChildFailure(f"CHILD_EXITED_BEFORE_ACTION_TICK_{tick}")
            if _isolation.time.perf_counter() >= deadline:
                raise _isolation.ChildFailure(f"CHILD_ACTION_TIMEOUT_TICK_{tick}")
            _isolation.time.sleep(0.001)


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
        self._old_bootstrap = _isolation._bootstrap
        _isolation.time.sleep = lambda _seconds: None
        _isolation._bootstrap = _s40_bootstrap
        try:
            self._owner = IsolatedRunner()
        except BaseException:
            _isolation._bootstrap = self._old_bootstrap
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
            child = S40ChildProcess(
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
            _isolation._bootstrap = self._old_bootstrap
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
