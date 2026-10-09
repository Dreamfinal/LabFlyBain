# D120 synthetic Protocol V0 freeze-readiness matrix

Date: 2026-10-09 (Asia/Bangkok)
State: **S10 / LAB_READY / UNFROZEN**; A5 **S99 archived**
Verdict: **FREEZE_CANDIDATE** — design contract is internally specified; fresh independent acceptance and separate owner freeze approval remain required. This is not a freeze or S20 authorization.

| D119 finding | D120 contract resolution | Static evidence | Remaining S20 evidence |
|---|---|---|---|
| F1 — schema field mismatch and inadequate parity proof | Seven-field allowlist includes wire `schema`; exact types/bounds, canonical UTF-8/LF/hash and reject rules; separate readers consume one tape under divergent scripts and local ledgers | `observation-schema-d120.json`; `two-consumer-divergence.json`; `test_contract.py` | Implemented encoder/consumer hashes, runtime, replay hashes, process isolation |
| F2 — generator draws, placement, drop masks, overflow, causal witness | Addressed SplitMix64 fields and rejection draws; fixed recipe and address allocations; pair-shared noise/masks; F6 mask list proves actual post-drop witness; four-record hard cap fails closed; prefix evaluator scans assigned family only | PRNG, F1/F2/F4/F6 recipe/prefix/decoy vectors; static tests | Full generator/evaluator implementation and exhaustive conformance |
| F2 — matched nuisance versus intended co-occurrence | Pair exactness lists nuisance marginals; F5/F7 co-occurrence is explicitly the intended signal; leakage audit uses equally weighted target/decoy pairs and one-column balanced accuracy <=0.55 | Protocol §3; spec §E | Population audit, exact pair balance, no-leak verification before contestant access |
| F3 — score denominators and operating-point selection | All requested/denied/delivered/false/late/missed formulas and denominators fixed; objective normalized; A/B matching is deterministic DEV-only with tie order and `NOT_MATCHED`; LOCKED uses frozen tuples | Metric example plus calculation assertions; plan score strings | Runtime evaluator conformance; no locked selection/interpolation |
| F4 — two-batch inference ambiguity | Exactly two predeclared batches; pooled 32-pair/family primary; batch-stratified 10,000 paired bootstrap; nearest-rank CI; A batch recall differences strictly >0; B batch route reduction strictly >0 with recall equivalence; explicit zero handling; family guard, descriptive McNemar, full outcome definitions | Analysis seed/vector, plan and protocol | Independent implementation conformance before locked execution; locked runs remain S70 only |
| F5 — S10 versus S20 pins and seed custody | S10 freezes design and expected vectors; S20 must pin actual executable hashes/runtime and pass parity/replay/isolation before corpus; versioned correction on mismatch. Seed master >=32 random bytes; independent exactly 32-byte salt per batch and batch-domain commitment; D118 8-byte commitments excluded | Protocol §6; plan `freeze_pins`; no secret created | Evaluator escrow and publish both commitments before later locked generation |

## Readiness boundary

The D120 static package resolves F1–F5 at design level. Implementation hashes, runtime and executable replay are deliberately S20 gates. The static fixtures do not establish that a generator works or that either policy performs well. No corpus, controller, calibration, locked output, social content, FlyWire dependency, A5 change, freeze or state transition is part of D120.

All source documents use the same observation allowlist, split sizes, metric formulas, operating-point selection, pooled inference, seed custody and lifecycle boundary. Fresh independent review may return `NO_GO` only for a concrete remaining contract contradiction that makes implementation, reproducibility, or fairness impossible. Stylistic or optional assurance preferences alone do not reopen S10.
