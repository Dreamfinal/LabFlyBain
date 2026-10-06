# D-092 — S80 locked Cost/Time/Quality analysis

Date: 2026-10-06, Asia/Bangkok.
Source S70 commit:
`2408729bb7100311332ce9c801a56c05dcc2516f` (D-091).

## Decision boundary

D-092 performs the first S80 analysis of the accepted D-091 locked stage under
frozen A5 Protocol V1. D-089 aborted scientific outputs are not opened, merged,
selected, scored, or included.

**S80 result: no declared Fly quality or cost advantage.**

Both controllers remain usable-safe under the frozen safety thresholds, but Fly
fails the declared quality-advantage gate and CPU cost remains INCONCLUSIVE under
the unchanged resolution-limited `process_time_ns` method.

S80 analysis is reproducible and advances the canonical lifecycle to
**S90 — DECISION**. D-092 does not retune either contestant or create a new
hypothesis/protocol.

## Sources and reproducibility

Analyzer:
`scripts/a5_s80/a5_s80_analyze.py`

Committed output:
`experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/analysis.json`

Pinned inputs:
- D-091 verifier: 842,410 bytes, SHA-256
  `33d36939c4fc6a9b4ee4258e5078a5efa62f7a407e7fb2813a4c3ca4928b80ee`;
- D-076 locked evaluator labels: 883,272 bytes, SHA-256
  `a27995be11c762d7367b90a8c0f00770cb247031ce16291da06439c41f9913b2`;
- analyzer: 24,326 bytes, SHA-256
  `63a031645e09e0babdfe0a6b44c7e849ffb42f868c9c30acad46bf1505c0137b`;
- analysis: 29,821 bytes, SHA-256
  `ff9187fc3771fa113bf8e2a134380bb9165b740b78f8732ada36b8091169dfcc`.

The analyzer uses only D-091 plus D-076 labels. Quality uses repetition 0 because
the S70 structural verifier proves five-repetition deterministic equality. Timing
uses the frozen five-repetition per-run medians. F11 jitter twins retain
quality_weight=0 and serve invariance only.

The Protocol V1 deterministic 10,000-replicate family-stratified bootstrap and
exact SHA-based draw recipe are used for confidence intervals.

## Validity / safety

Fresh CPython 3.14.4 conformance in D-092: **54/54 PASS**.

Frozen validity checks used by analysis:
- S70 structural verifier PASS;
- UNKNOWN suffix ABSTAIN compliance 100%;
- SILENCE requests 0 for both controllers;
- F11 jitter invariance PASS;
- minimum evidence PASS;
- structural memory and incremental RSS ceilings PASS;
- no D-089 scientific output included.

Fine CPU timing remains **INCONCLUSIVE** by frozen D-083 handling. This prevents
a formal cost/speed advantage claim but does not block the quality analysis.

Both Code and Fly pass controller safety and attention safety.

## Primary quality result

| Metric | Code | Fly | Fly - Code |
|---|---:|---:|---:|
| Material onset request recall, macro 7 families | 1.0000 | 1.0000 | 0.0000 |
| Deadline delivery recall, macro 7 families | 0.995536 | 0.933036 | -0.062500 |
| Stable repeat/nuisance request rate, macro F01-F12 | 0.0000 | 0.0000 | 0.0000 |
| Initial recall, macro F01-F12 | 1.0000 | 1.0000 | 0.0000 |

Frozen paired 95% bootstrap intervals for Fly-minus-Code:
- stable request-rate difference: **[0.0000, 0.0000]**;
- onset recall difference: **[0.0000, 0.0000]**;
- delivery recall difference:
  **[-0.072917, -0.050595]**.

The declared quality-advantage gate requires Fly stable false-request difference
<= -0.02 with upper CI < -0.01 while recall/delivery remain noninferior.
Fly fails because stable false-request rate is already zero for both contestants,
and Fly delivery is materially lower.

**Quality advantage: FAIL.**

No fixed material-family subgroup passes the Bonferroni advantage gate.

## F10 explains the quality difference

All seven material families have identical intrinsic onset request recall 1.0.
Six of seven also have identical delivery recall 1.0.

The exception is F10:
- Code: request hit 192/192; delivered 186/192 = **96.875%**;
- Fly: request hit 192/192; delivered 102/192 = **53.125%**.

Independent raw-JSON recomputation reproduces these counts exactly.

F10 total requests / denials:
- Code: 2,022 requests; 998 denials;
- Fly: 11,712 requests; 10,523 denials.

Across all scored primary runs:
- Code: 11,925 requests; 5,455 denials;
- Fly: 62,688 requests; 54,655 denials.

Fly therefore generates about 5.26x as many requests overall. Under the frozen
4-per-64 attention budget, the extra transient/settling requests consume routing
capacity before some F10 material events. The controller still intrinsically
detects every F10 onset; the loss occurs at delivery.

Stable false requests remain zero for both. The problem is transient request
density outside stable denominators, not stable habituation failure.

## Biological dynamics

Fly passes both declared dynamics characterization gates:
- F01 habituation ratio median: **0.197988**;
  upper 95% bootstrap bound: **0.197988**; gate <=0.35 / upper <=0.50: PASS.
- F09 g=256 normalized recovery median: **0.936404**; gate >=0.80: PASS.

Independent direct replay recomputation reproduces both medians from 64 F01 runs
and 16 g=256 F09 runs.

These prove the selected Fly mechanism exhibits the intended habituation and
long-gap recovery behavior. They do not by themselves establish a newsroom
advantage.

## F09 gap behavior

Fly reappearance request/delivery recall:
- g=1: 0.0 / 0.0;
- g=16: 1.0 / 1.0;
- g=64: 1.0 / 1.0;
- g=256: 1.0 / 1.0.

Code:
- g=1: 1.0 / 1.0;
- g=16: 0.0 / 0.0;
- g=64: 0.0 / 0.0;
- g=256: 1.0 / 1.0.

These are declared characterization results, not a separate superiority claim.

## Time and resources

Formal CPU cost comparison is **INCONCLUSIVE** because the frozen
`process_time_ns` measurements remain resolution-limited. Cost advantage is
therefore not claimable.

Protocol-required full-wall timing is reported descriptively:
- Code primary-run median full wall: **154.183 ms**;
- Fly primary-run median full wall: **70.082 ms**;
- paired median Fly/Code full-wall ratio: **0.4583**.

This is operationally interesting but is not the frozen cost-advantage gate.

Maximum incremental peak RSS:
- Code: **6,823,936 bytes**;
- Fly: **6,643,712 bytes**.

Frozen structural numeric storage:
- Code: 960 persistent / <=1,280 working bytes;
- Fly: 192 persistent / <=704 working bytes.

Both are far below the frozen ceilings. Fly's descriptive wall/memory footprint
is favorable, but D-092 does not promote it into a formal advantage claim.

## Shared representation blind spots

F05 and F13 each contain 128 locked raw material transitions marked as
representation loss. Both Code and Fly deliver 0/128 for each family because the
frozen sensory representation aliases those raw changes.

This is a scope limitation of A5 representation, not evidence that either
controller failed to react to distinguishable input.

## S80 interpretation

A5 answers the bounded D-086 question as follows:

- Fly is a real habituation/re-novelty mechanism: its biological dynamics gates
  pass.
- Fly and Code both intrinsically detect all scored material onsets.
- Fly does not reduce stable false requests because Code is already at zero.
- Under the common 4/64 attention budget, Fly's much higher transient request
  volume causes a substantial F10 delivery penalty.
- The formal quality advantage gate fails.
- The formal cost advantage is INCONCLUSIVE on this host/timer.
- No material-family subgroup advantage passes.

Therefore **A5 supplies no declared non-dominated Fly advantage** under frozen V1.

The raw full-wall and structural-memory signal may motivate a separately frozen
future experiment, but it cannot be used to retune A5 or claim that Fly won.

## S90 recommendation

Enter **S90 — DECISION**.

Recommended action: **park A5 without retuning**. Preserve the negative
superiority result and the useful mechanism findings.

If the owner elects to continue Fly research, do so only as a new hypothesis and
protocol (for example an explicitly fixed attention-budget/latency experiment),
not as an A5 repair. A production/shadow pilot is not justified by A5 because no
declared advantage gate passed.

Evidence:
- [analysis](../experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/analysis.json)
- [validation](../experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/validation.json)
- [checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/checkpoint.json)
