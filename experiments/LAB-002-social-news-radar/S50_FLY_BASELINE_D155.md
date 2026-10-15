# D-155 — Official S50 Fly-inspired-32 DEVELOPMENT freeze

Date: 2026-10-15 (Asia/Bangkok)
State: S50 / FLY_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Run plan: D154
Execution commit: `f4289a69dd42d8b7191712e99261d6f516d6088f`
Implementation commit: `4d3c217`

## Verdict

**S50 EXIT CANDIDATE — Fly path and DEV comparator dispositions frozen.**

The single D155 official one-pass Fly-inspired-32 DEVELOPMENT sweep completed
all 32 configurations x 448 episodes = **14,336 fresh AppContainer children**.
No manual selection rerun occurred. Frozen Code was read-only and was not
recalibrated or rerun. Locked LAB-002 data was not used.

## Frozen Fly winner

Winner index: **18**

Frozen tuple:
- eta = 250
- decay_milli = 875
- beta = 750
- novelty_weight = 2
- theta = 1200

Frozen DEVELOPMENT objective:
- exact: `2029851 / 2293760`
- decimal: `0.8849448067801339`

Winner macro recall:
- exact: `25 / 28`
- decimal: `0.8928571428571429`

Winner route fraction:
- exact: `2551 / 114688`
- decimal: `0.022242954799107144`
Winner request accounting:
- requested = 2,809
- delivered = 2,551
- denied = 258
- on-time delivered targets = 100 / 112
- false requests = 2,697
- false deliveries = 2,451

Family recall:
- F1 = 16/16
- F2 = 10/16
- F3 = 11/16
- F4 = 15/16
- F5 = 16/16
- F6 = 16/16
- F7 = 16/16

Config 26 has the same exact objective and the same aggregate action digest as
config 18. The frozen lower-index tie rule therefore selects config 18.

## Frozen DEV competitiveness/comparator dispositions

Independent recomputation from all 32 Fly rows and all 32 frozen Code rows
confirms:
- 12 Fly tuples survive the global weak-dominance veto:
  `[1,2,5,9,10,13,17,18,21,25,26,29]`;
- Condition A: **MATCHED**
  - Fly index 1
  - Code index 9
  - Fly-minus-Code macro recall = `-1/7`
  - route-fraction gap = `41/14336`;
- Condition B: **NOT_MATCHED**.

These are DEV-only frozen comparator dispositions. They are **not** a locked
benchmark result and do not imply a Fly advantage. In particular, the matched A
pair has lower Fly recall than Code.
## Independent result audit

A stdlib-only D155 verifier independently recomputes:
- all 32 Fly tuple identities/order;
- all 448 action-hash entries/config and combined action-hash digests;
- request/false-delivery conservation;
- exact family/macro recall;
- exact route fraction and DEVELOPMENT objective;
- Fly winner and lower-index tie handling;
- complete all-32-Code weak-dominance veto;
- frozen A/B comparator matching and tie rules;
- deterministic selection SHA-256;
- frozen Code result pins;
- resource hard ceilings and isolation invariants;
- post-run DEVELOPMENT data pins;
- stderr Fly config sequence 0..31 and stdout summary.

Audit verdict: **PASS, errors = []**.

Result artifact:
- bytes = 1,199,892
- SHA-256 =
  `96870c12cbcadcc816cfdb47f59428e6417a0e9b9a87b108b01da06a3e46c9b5`
- deterministic selection SHA-256 =
  `0e5b6c38fd035cc898105277dc22994319830f046568cedae276f6f97e8f4305`

## Resource / custody gates

Across all 14,336 Fly children:
- maximum process CPU = **0.078125 s <= 0.10000 s hard ceiling**;
- maximum peak RSS = **11,128,832 bytes <= 67,108,864 bytes**;
- one-core affinity: PASS;
- input/consumed tape hashes: PASS;
- two-lane AppContainer isolation: PASS;
- no capabilities: PASS;
- no tape/truth file grants: PASS.

Windows process-CPU timing is not qualified for comparative speed claims
(`cpu_qualified_episodes = 0` across the result summaries). D155 therefore
makes no Code-vs-Fly speed/resource advantage claim. S60 retains comparative
resource measurement-validity duties.
## Scope / lifecycle

Canonical DEVELOPMENT bytes remain pinned to D135/D151 values after the run.
Frozen D150 Code result remains unchanged and immutable.
No locked LAB-002 batch was generated or inspected.
No S60 transition or benchmark occurred.

D155 freezes:
- the Fly winner;
- all 32 Fly DEV rows/action hashes;
- the DEV all-Code dominance veto outcomes;
- the A/B condition dispositions and comparator pairs.

This does **not** open S60 automatically.

**Exact next:** fresh independent S50 exit review of D155 evidence. If accepted,
request a separate owner decision before S50 -> S60 / BENCHMARK_READY.

Evidence:
- `manifests/d155-s50-fly-baseline/fly32-dev-result.json`
- `manifests/d155-s50-fly-baseline/result-audit.json`
- `manifests/d155-s50-fly-baseline/verify_result.py`
- `manifests/d155-s50-fly-baseline/run-stdout.json`
- `manifests/d155-s50-fly-baseline/run-stderr.log`
