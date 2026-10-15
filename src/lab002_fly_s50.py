"""LAB-002 S50 Fly-inspired-32 DEVELOPMENT implementation.

S50 scope only. Frozen Code evidence is immutable. Fly receives the same
canonical observation rows through the inherited S40 AppContainer runner and
never receives evaluator truth, quota state, split metadata, or file handles.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import itertools
from typing import Mapping, Sequence

from lab002_code_s40 import (
    CodeRunnerPool,
    LoadedEpisode,
    aggregate_config,
    encode_actions,
    load_dev_corpus,
)


FLY_GRID = (
    (125, 250),
    (875, 937),
    (750, 875),
    (1, 2),
    (1200, 2400),
)
FLY_TUPLES = tuple(itertools.product(*FLY_GRID))


class S50Invalid(ValueError):
    pass


@dataclass(frozen=True)
class FlyConfig:
    index: int
    eta: int
    decay_milli: int
    beta: int
    novelty_weight: int
    theta: int

    @property
    def values(self) -> tuple[int, int, int, int, int]:
        return (
            self.eta,
            self.decay_milli,
            self.beta,
            self.novelty_weight,
            self.theta,
        )


def fly_configs() -> tuple[FlyConfig, ...]:
    if len(FLY_TUPLES) != 32:
        raise S50Invalid("FLY_GRID_NOT_32")
    return tuple(FlyConfig(i, *values) for i, values in enumerate(FLY_TUPLES))


def _clip(value: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, value))


class FlyPolicy:
    """Trusted reference implementation of frozen Fly-inspired-32 equations."""

    def __init__(self, config: FlyConfig):
        self.config = config
        self.h = [0] * 16
        self.z = [0] * 16
        self.age = [256] * 16

    def consume(self, row: Mapping[str, object]) -> int | str:
        counts = row["group_count"]
        intensities = row["group_intensity_milli"]
        if (
            not isinstance(counts, list)
            or not isinstance(intensities, list)
            or len(counts) != 16
            or len(intensities) != 16
        ):
            raise S50Invalid("WIRE_VECTOR_SHAPE")
        scores = [0] * 16
        for group in range(16):
            x = intensities[group]
            count = counts[group]
            if type(x) is not int or type(count) is not int:
                raise S50Invalid("WIRE_INTEGER_TYPE")
            old_h = self.h[group]
            age1 = min(256, self.age[group] + 1)
            r = max(0, x - old_h)
            if count > 0:
                v = _clip(250 * min(count, 4) + 16 * min(age1, 47), 0, 1000)
                self.age[group] = 0
            else:
                v = 0
                self.age[group] = age1
            self.h[group] = _clip(
                (self.config.decay_milli * old_h) // 1000
                + (self.config.eta * x) // 1000,
                0,
                4000,
            )
            self.z[group] = _clip(
                (self.config.beta * self.z[group]) // 1000 + r + v,
                0,
                8191,
            )
            scores[group] = self.z[group] + self.config.novelty_weight * v
        best = max(scores)
        if best < self.config.theta:
            return "SKIP"
        return scores.index(best)
def consumer_source(config: FlyConfig) -> str:
    """Return low-overhead child code exactly equivalent to FlyPolicy."""
    eta, decay, beta, novelty_weight, theta = config.values
    return f"""_CM=b'"group_count":['
_IM=b'"group_intensity_milli":['
_ETA={eta}
_DECAY={decay}
_BETA={beta}
_NOVELTY_WEIGHT={novelty_weight}
_THETA={theta}
_h=[0]*16
_z=[0]*16
_age=[256]*16

def consume(row_bytes):
    cs=row_bytes.find(_CM)+15
    ce=row_bytes.find(b']',cs)
    xs=row_bytes.find(_IM,ce)+25
    xe=row_bytes.find(b']',xs)
    counts=row_bytes[cs:ce].split(b',')
    intensities=row_bytes[xs:xe].split(b',')
    h=_h; z=_z; age=_age
    best=-1000000000
    best_group=0
    for g in range(16):
        x=int(intensities[g])
        count=counts[g][0]-48
        old_h=h[g]
        age1=age[g]+1
        if age1>256: age1=256
        r=x-old_h
        if r<0: r=0
        if count>0:
            c4=count if count<4 else 4
            a47=age1 if age1<47 else 47
            v=250*c4+16*a47
            if v>1000: v=1000
            age[g]=0
        else:
            v=0
            age[g]=age1
        hv=(_DECAY*old_h)//1000+(_ETA*x)//1000
        if hv<0: hv=0
        elif hv>4000: hv=4000
        h[g]=hv
        zv=(_BETA*z[g])//1000+r+v
        if zv<0: zv=0
        elif zv>8191: zv=8191
        z[g]=zv
        score=zv+_NOVELTY_WEIGHT*v
        if score>best:
            best=score
            best_group=g
    return best_group if best>=_THETA else "SKIP"
"""


class FlyRunnerPool(CodeRunnerPool):
    """S50 alias over the immutable S40 causal AppContainer runner."""


def select_winner(results: Sequence[Mapping[str, object]]) -> int:
    if len(results) != 32:
        raise S50Invalid("RESULT_COUNT")
    best_index = 0
    best = Fraction(*results[0]["development_objective_exact"])
    for index in range(1, 32):
        value = Fraction(*results[index]["development_objective_exact"])
        if value > best:
            best = value
            best_index = index
    return best_index


def _metric(row: Mapping[str, object], key: str) -> Fraction:
    return Fraction(*row[key])


def _code_dominators(
    code_rows: Sequence[Mapping[str, object]],
    fly_row: Mapping[str, object],
) -> tuple[int, ...]:
    fr = _metric(fly_row, "macro_recall_fraction")
    fq = _metric(fly_row, "route_fraction_exact")
    out = []
    for i, row in enumerate(code_rows):
        cr = _metric(row, "macro_recall_fraction")
        cq = _metric(row, "route_fraction_exact")
        if cr >= fr and cq <= fq:
            out.append(i)
    return tuple(out)
def freeze_comparators(
    code_rows: Sequence[Mapping[str, object]],
    code_frontier: Sequence[int],
    fly_rows: Sequence[Mapping[str, object]],
) -> dict:
    """Freeze Protocol V1 A/B DEV comparator dispositions."""
    if len(code_rows) != 32 or len(fly_rows) != 32:
        raise S50Invalid("COMPARATOR_RESULT_COUNT")
    frontier = tuple(code_frontier)
    if not frontier:
        raise S50Invalid("EMPTY_CODE_FRONTIER")

    per_fly = []
    survivors = []
    for i, fly in enumerate(fly_rows):
        dominators = _code_dominators(code_rows, fly)
        item = {
            "fly_index": i,
            "code_dominator_indices": list(dominators),
            "competitive": not bool(dominators),
        }
        per_fly.append(item)
        if not dominators:
            survivors.append(i)

    def condition_a() -> dict:
        if not survivors:
            return {"condition": "A", "disposition": "NOT_COMPETITIVE"}
        pairs = []
        for fi in survivors:
            fly = fly_rows[fi]
            fr = _metric(fly, "macro_recall_fraction")
            fq = _metric(fly, "route_fraction_exact")
            eligible = []
            for ci in frontier:
                code = code_rows[ci]
                cr = _metric(code, "macro_recall_fraction")
                cq = _metric(code, "route_fraction_exact")
                gap = abs(cq - fq)
                if gap <= Fraction(1, 200):
                    eligible.append((ci, cr, cq, gap))
            if not eligible:
                continue
            ci, cr, cq, gap = min(
                eligible,
                key=lambda x: (-x[1], x[3], (x[2] + fq) / 2, x[0]),
            )
            pairs.append({
                "fly_index": fi,
                "code_index": ci,
                "fly_minus_code_recall": fr - cr,
                "matched_axis_gap": gap,
                "mean_route_fraction": (cq + fq) / 2,
            })
        if not pairs:
            return {"condition": "A", "disposition": "NOT_MATCHED"}
        best = min(
            pairs,
            key=lambda p: (
                -p["fly_minus_code_recall"],
                p["matched_axis_gap"],
                p["mean_route_fraction"],
                p["fly_index"],
                p["code_index"],
            ),
        )
        return {
            "condition": "A",
            "disposition": "MATCHED",
            "fly_index": best["fly_index"],
            "code_index": best["code_index"],
            "fly_minus_code_recall_exact": [
                best["fly_minus_code_recall"].numerator,
                best["fly_minus_code_recall"].denominator,
            ],
            "route_gap_exact": [
                best["matched_axis_gap"].numerator,
                best["matched_axis_gap"].denominator,
            ],
        }

    def condition_b() -> dict:
        if not survivors:
            return {"condition": "B", "disposition": "NOT_COMPETITIVE"}
        pairs = []
        for fi in survivors:
            fly = fly_rows[fi]
            fr = _metric(fly, "macro_recall_fraction")
            fq = _metric(fly, "route_fraction_exact")
            eligible = []
            for ci in frontier:
                code = code_rows[ci]
                cr = _metric(code, "macro_recall_fraction")
                cq = _metric(code, "route_fraction_exact")
                gap = abs(cr - fr)
                if gap <= Fraction(1, 50):
                    eligible.append((ci, cr, cq, gap))
            if not eligible:
                continue
            ci, cr, cq, gap = min(
                eligible,
                key=lambda x: (x[2], x[3], (x[2] + fq) / 2, x[0]),
            )
            pairs.append({
                "fly_index": fi,
                "code_index": ci,
                "code_minus_fly_route": cq - fq,
                "matched_axis_gap": gap,
                "mean_route_fraction": (cq + fq) / 2,
            })
        if not pairs:
            return {"condition": "B", "disposition": "NOT_MATCHED"}
        best = min(
            pairs,
            key=lambda p: (
                -p["code_minus_fly_route"],
                p["matched_axis_gap"],
                p["mean_route_fraction"],
                p["fly_index"],
                p["code_index"],
            ),
        )
        return {
            "condition": "B",
            "disposition": "MATCHED",
            "fly_index": best["fly_index"],
            "code_index": best["code_index"],
            "code_minus_fly_route_exact": [
                best["code_minus_fly_route"].numerator,
                best["code_minus_fly_route"].denominator,
            ],
            "recall_gap_exact": [
                best["matched_axis_gap"].numerator,
                best["matched_axis_gap"].denominator,
            ],
        }

    return {
        "code_frontier_indices": list(frontier),
        "surviving_fly_indices": survivors,
        "per_fly_competitiveness": per_fly,
        "A": condition_a(),
        "B": condition_b(),
    }
