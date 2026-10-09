# D120 — Final synthetic protocol contract completion

Date: 2026-10-09 (Asia/Bangkok)
Base: `ba00ab5ac650bff3e9b56b79a7d9f95daff27fc3`
State: **LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99 archived**
Readiness verdict: **FREEZE_CANDIDATE**

## Decision

D120 completes one consolidated S10 correction block for D119's five findings. The design documents are aligned and static no-network checks pass. This recommendation does not freeze Protocol V0, authorize S20, or certify a generator or policy. Fresh independent acceptance and the owner's separate freeze decision remain required.

## Corrections

- **F1:** `schema` is one of exactly seven wire fields. Types, bounds, UTF-8 compact sorted-key JSON, LF rules, exact-byte SHA-256, strict rejection, and policy-local action/quota state are now explicit. Two independent fixture readers receive the same future bytes while scripted actions and ledgers differ.
- **F2:** the spec pins addressed PRNG/rejection draws, field ordinals, all seven recipes, pair keys, start placement, background, valid drop-mask enumeration, four-record overflow failure, evaluator prefix scan and generation failure. F6 masks preserve an actual post-drop witness. F5/F7 pair exact nuisance marginals while changing only intended within-tick co-occurrence. Leakage uses equally weighted matched pairs, not the 25% positive full population.
- **F3:** requested/denied/delivered, false request/delivery, false request rate, route fraction, recall, late/missed, and development objective now have exact numerators and denominators. A/B operating-point selection, tie order, `NOT_MATCHED`, DEV-only selection and locked tuple reuse are frozen.
- **F4:** exactly two locked batches are predeclared. Pooled 32-pair/family recall difference is primary; batch-stratified paired bootstrap, nearest-rank intervals, batch consistency, family guard, descriptive McNemar and all decision classes are specified.
- **F5:** S10 freezes design and expected vectors. S20 must pin executable hashes/runtime and pass conformance, replay/hash, parity and isolation checks before corpus creation. Future locked seed masters contain at least 32 cryptographically random bytes; each batch uses an independently sampled, exactly 32-byte salt and batch-domain commitment. D118's eight-byte commitments are not reused.

## Validation

- `python -m unittest discover -s tests/synthetic_attention_d120 -v`: **8/8 PASS**.
- `python -m unittest discover -s tests/synthetic_attention_d118 -v`: **3/3 PASS**.
- `python -m unittest discover -s tests/browser_scout_d108 -v`: **13/13 PASS**.
- `PYTHONPATH=src python -m unittest discover -s tests/social_radar -v`: **89/89 PASS**.
- D120 machine plan, schema, golden vectors and two-consumer fixture JSON: **PASS**.
- `git diff --check`: **PASS**.

The D120 fixtures cover addressed PRNG and bounded draws, representative F1 construction, F1/F2/F4/F6 prefix/decoy vectors, F5/F7 pair marginals and co-occurrence, exact metric/objective examples, wire allowlist/bounds, consumer byte/hash parity and local ledger divergence. These are static contract vectors; no generated episode or benchmark was run.

## Scope and remaining gate

No Code/Fly implementation or calibration, episode or locked data generation, winner benchmark, social raw-content access, FlyWire dependency, A5 retuning, Protocol freeze, or S20 transition occurred. Existing untracked `docs/`, `translations/`, `third_party/`, and `journal/2026-10-06-s40-b5-technical-vr-smoke.md` were preserved and excluded.

No concrete design contradiction remains in this D120 package. The remaining work is the separately gated S20 implementation proof and later independent review/owner decision; both can proceed only after freeze approval. If the fresh reviewer finds a concrete reproducibility or fairness contradiction, return `NO_GO` with that exact contradiction. No stylistic preference alone reopens S10.

## Artifacts

See the D120 checkpoint for SHA-256 and byte-size pins. Authoritative files are the D120 Protocol, generator/evaluator/mechanism specification, machine plan, canonical schema, freeze-readiness matrix, golden vectors, two-consumer fixture, tests, journal, and append-only decision/current state updates.
