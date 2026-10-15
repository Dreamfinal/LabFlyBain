# D-165 — Locked A/B generation seal

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Commitment plan: D164 / `e6766cc`
Implementation: `8749d51`

## Verdict

**Both locked batches generated exactly once and generation hashes are sealed.
Controller execution has not started.**

Batch A:
- 448 episodes / 114,688 rows
- visible SHA-256:
  `3902d93ed8102344ef8d97f6d17d3bb76fbbdd2a34abbd08e48d8983725887d9`
- evaluator truth SHA-256:
  `c4c62df9c997134e6859a868dbae120daa66b523cf0dc1a1c629cc92e7991658`
- target/decoy pair checks: 112
- max one-column nuisance balanced accuracy: 0.5

Batch B:
- 448 episodes / 114,688 rows
- visible SHA-256:
  `63e04289e4a03c292ffd818ebcb2ae0a162580ceaaf461f73dbab6a204786138`
- evaluator truth SHA-256:
  `c5c0732ee3f8eece23b424d3dc7c0d87c292dfa64514031670d5569fbc1b8d78`
- target/decoy pair checks: 112
- max one-column nuisance balanced accuracy: 0.5

Generation used the two precommitted D164 secrets exactly once. No retry,
replacement, top-up or outcome-based batch choice occurred.

## Independent seal verification

The D165 verifier reads external custody but emits no seed/salt/master. It
confirms:
- external secret commitments match D164 public A/B commitments;
- visible/truth bytes match public generation seals;
- contestant/evaluator manifests match public hashes;
- internal generation records match commitments and public hashes;
- deterministic regeneration is recorded as 448/448 identical tape hashes;
- role counts are 112 positive / 112 paired decoy / 224 background negative;
- pair/prefix checks pass;
- A/B visible and truth hashes differ;
- controller execution has not started.

Verifier verdict: **PASS, errors=[]**.

## Custody boundary

Raw locked observations/truth and secret material remain outside Git under
evaluator custody. Git receives only commitments and hashes.

Seed/salt/derived PRNG master remain unrevealed.

No Code/Fly output, locked quality comparison or S80 inference has been read.

## Exact next

Commit/push D165 generation seals. Only then execute frozen condition A Code9 /
Fly1 once on locked A and once on locked B, storing raw action/resource traces
outside Git and publishing output hashes. B remains NOT_MATCHED and is not run
as a separate condition.
