# D-150 — Official S40 Code-32 DEVELOPMENT baseline freeze

Date: 2026-10-15 (Asia/Bangkok)
State: S40 / BASELINES_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Run plan: D149
Execution commit: `a285a5c168baa3839dd7e72b233e18c89c495e0d`
Implementation commit: `2571b31b7410a30cce10964929d7d9b663933f99`

## Verdict

**S40 EXIT CANDIDATE — Code baseline reproducibly selected and frozen.**

The single D150 official one-pass Code-32 DEVELOPMENT sweep completed all
32 configurations x 448 episodes = **14,336 fresh AppContainer children**.
No manual selection rerun occurred. Fly and locked LAB-002 data were not used.

## Frozen Code winner

Winner index: **17**

Frozen tuple:
- alpha = 250
- kappa = 64
- lambda_milli = 750
- repeat_weight = 16
- theta = 2048

Frozen DEVELOPMENT objective:
- exact: `390179 / 458752`
- decimal: `0.8505227225167411`

Winner macro recall:
- exact: `6 / 7`
- decimal: `0.8571428571428571`

Winner route fraction:
- exact: `1417 / 114688`
- decimal: `0.012355259486607142`
Winner request accounting:
- requested = 4,146
- delivered = 1,417
- denied = 2,729
- on-time delivered targets = 96 / 112
- false requests = 4,050
- false deliveries = 1,321
- false requests per 1000 opportunities = 35.313197544642854

Family recall:
- F1 = 16/16
- F2 = 0/16
- F3 = 16/16
- F4 = 16/16
- F5 = 16/16
- F6 = 16/16
- F7 = 16/16

Config 19 has the same exact DEVELOPMENT objective as config 17.
The frozen lower-index tie rule therefore selects config 17.

## Frozen Code Pareto frontier

Independent recomputation confirms the frozen frontier indices:

`[9, 10, 17]`

Frontier recall/route points:
- config 9: recall 15/28; route 645/114688
- config 10: recall 5/7; route 479/57344
- config 17: recall 6/7; route 1417/114688

Exact-metric duplicates retain the lower index as required.

## Independent result audit

A stdlib-only D150 verifier independently recomputes:
- all 32 tuple identities/order;
- all 448 action-hash entries/config and combined action-hash digests;
- request/false-delivery conservation;
- exact family/macro recall;
- exact route fraction and DEVELOPMENT objective;
- winner and lower-index tie handling;
- full Code Pareto frontier;
- deterministic selection SHA-256;
- resource hard ceilings and isolation invariants;
- post-run DEVELOPMENT data pins;
- stderr config sequence 0..31 and stdout summary.
Audit verdict: **PASS, errors = []**.

Result artifact:
- bytes = 1,189,662
- SHA-256 =
  `5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`
- deterministic selection SHA-256 =
  `428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e`

## Resource / custody gates

Across all 14,336 children:
- maximum process CPU = **0.09375 s <= 0.10000 s hard ceiling**;
- maximum peak RSS = **11,067,392 bytes <= 67,108,864 bytes**;
- one-core affinity: PASS;
- input/consumed tape hashes: PASS;
- two-lane AppContainer isolation: PASS;
- no capabilities: PASS;
- no tape/truth file grants: PASS.

Windows process-CPU timing is **not qualified for comparative speed claims**
(`cpu_qualified_episodes = 0` across the result summaries). D150 therefore
makes no Code speed/resource advantage claim. S60 retains comparative resource
measurement-validity duties. This does not invalidate the hard-ceiling pass.

## Scope / lifecycle

Canonical DEVELOPMENT bytes remain pinned to D135/D141 values after the run.
No Fly-inspired-32 implementation or evaluation occurred.
No locked LAB-002 batch was generated or inspected.
No benchmark/winner-between-Code-and-Fly claim is made.

D150 freezes the Code winner and complete Code DEV Pareto frontier.
This does **not** open S50 automatically.

**Exact next:** fresh independent S40 exit review of D150 evidence. If accepted,
request a separate owner decision before S40 -> S50 / FLY_READY.

Evidence:
- `manifests/d150-s40-code-baseline/code32-dev-result.json`
- `manifests/d150-s40-code-baseline/result-audit.json`
- `manifests/d150-s40-code-baseline/verify_result.py`
- `manifests/d150-s40-code-baseline/run-stdout.json`
- `manifests/d150-s40-code-baseline/run-stderr.log`
