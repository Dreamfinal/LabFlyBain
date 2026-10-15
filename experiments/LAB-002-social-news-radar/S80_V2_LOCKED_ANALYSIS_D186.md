# D-186 — Protocol V2 S80 locked analysis

Date: 2026-10-15 (Asia/Bangkok)
State: S80 / ANALYZING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Owner-open checkpoint: D185 / `8330f86`
Frozen comparison: condition A Code9 vs Fly1
Condition B: NOT_MATCHED

## Verdict

**VALID ANALYSIS — continuation disposition: INCONCLUSIVE.**

The sealed V2 inputs and results reproduce exactly to the D180/D181/D183/D184
pins. No controller rerun, batch regeneration, retuning, reselection or rematch
occurred.

Condition A does **not** pass. Fly has substantially lower locked recall in both
batches and pooled, and F4 violates the predeclared family guard. Condition B
remains the DEV-frozen `NOT_MATCHED` and cannot be promoted from locked results.

The result is not `CODE_DOMINATES`: Code has higher recall but also routes more
than Fly on the frozen A comparison, and B is not a second matched operating
point. Under the frozen outcome contract, the valid disposition is therefore
`INCONCLUSIVE`, not `NO_CONTINUATION`.

## Locked quality results

| Scope | Code recall | Fly recall | Fly-Code recall | Code route | Fly route |
|---|---:|---:|---:|---:|---:|
| Batch A | 59/112 = 52.6786% | 43/112 = 38.3929% | -1/7 = -14.2857 pp | 653/114688 = 0.5694% | 311/114688 = 0.2712% |
| Batch B | 54/112 = 48.2143% | 38/112 = 33.9286% | -1/7 = -14.2857 pp | 595/114688 = 0.5188% | 307/114688 = 0.2677% |
| Pooled | 113/224 = 50.4464% | 81/224 = 36.1607% | -1/7 = -14.2857 pp | 1248/229376 = 0.5441% | 618/229376 = 0.2694% |

Pooled Fly ROUTE reduction relative to Code is exactly `105/208 = 50.4808%`.
That workload reduction is real in this synthetic locked evidence, but it comes
with a 14.2857-point recall loss and cannot qualify through condition B because B
was frozen `NOT_MATCHED` before locked access.

Pooled false requests per 1,000 opportunities:
- Code: 6.299700
- Fly: 2.341134

## Paired inference

The predeclared 10,000-draw addressed bootstrap uses analysis master
`0x00000000D120A11A`, stream 8, and the frozen sampling address.

Pooled Fly-minus-Code recall:
- point estimate: `-1/7 = -14.2857 pp`
- 95% nearest-rank CI, ranks 250/9750:
  **[-1/7, -1/7] = [-14.2857, -14.2857] pp**
- ordered bootstrap draw distribution has one unique value: `-1/7`.

The first frozen bootstrap address reproduces the D124 golden vector:
raw `0xf6a05d9aab2f1902`, sampled positive-pair index `2`.

## Family evidence

F1, F2, F3, F5, F6 and F7 have pooled Fly-minus-Code recall difference exactly
zero. F4 is the sole difference:

- Batch A: Code 16/16, Fly 0/16, difference -1.0
- Batch B: Code 16/16, Fly 0/16, difference -1.0
- Pooled: Code 32/32, Fly 0/32, difference -1.0
- pooled F4 Bonferroni interval: [-1.0, -1.0]
- pooled exact two-sided McNemar: `1/2147483648 ≈ 4.6566e-10`

F4 therefore fails the predeclared guard `difference <= -0.10` in both batches
and pooled. The number of pooled families with positive Fly-minus-Code difference
is 0/7; A requires at least 5/7.

## Condition A gates

Pass:
- frozen matched pair is exactly Code9/Fly1;
- A and B absolute ROUTE-fraction gaps are each <= 0.005;
- sealed-input/hash/isolation/hard-resource validity passes.

Fail:
- pooled Fly-minus-Code recall >= +0.05;
- pooled CI lower bound > +0.05;
- batch A recall difference > 0;
- batch B recall difference > 0;
- at least 5/7 pooled family differences > 0;
- no family-guard failure.

Condition A continuation therefore fails.

## Condition B

Condition B remains `NOT_MATCHED` from DEVELOPMENT. By the frozen protocol it
cannot be rematched, upgraded or selected from locked outcomes. Its continuation
gate is ineligible regardless of the observed ~50.5% pooled ROUTE reduction.

## Resource validity

All V2 hard resource gates pass in both batches:
- child CPU hard ceiling: 600 s/episode;
- peak RSS hard ceiling: 64 MiB;
- observed max child CPU is at most 0.078125 s;
- observed max RSS is about 11.1 MiB.

CPU comparison remains **UNQUALIFIED** because CPU-qualified episodes are 0/448
for both policies in both batches. No Code-vs-Fly CPU-speed claim is made.

## Reproducibility

D186 analysis script:
`manifests/d186-s80-v2-analysis/analyze_v2_locked.py`

Frozen result:
`manifests/d186-s80-v2-analysis/analysis.json`

Result SHA-256:
`050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c`

A second analysis run from the same D185 checkpoint produced byte-identical
output. Frozen D124 contract tests pass 22/22.

## Boundary / exact next

D186 is the S80 analysis checkpoint, not an S90 decision.

Do not reinterpret `INCONCLUSIVE` as a real-world Fly failure or Code victory.
The experiment establishes a synthetic locked tradeoff: Fly routes much less but
loses substantial recall, concentrated entirely in F4, and the predeclared
continuation conditions do not qualify it.

Commit/push D186, then perform a fresh independent analysis review from the exact
committed checkpoint before any S90 transition.
