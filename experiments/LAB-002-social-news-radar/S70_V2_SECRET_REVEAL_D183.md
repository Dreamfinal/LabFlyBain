# D-183 — Protocol V2 post-seal seed/salt reveal and deterministic regeneration

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Reveal authority: D182 / `89c4769`

## Verdict

**PASS — post-seal V2 reveal is reproducible and matches every pre-sealed generation hash.**

D182 independently accepted the sealed D181 controller execution and analysis-
input manifest before reveal. D183 then publishes the already-existing D175 V2
seed/salt material for reproducibility and verifies it against the frozen
commitments and D180 generation seals.

No controller rerun occurs in D183. No locked quality/inference metric is
computed.

## Public reveal

The public reveal artifact contains, for both fresh V2 batches:
- batch identity;
- seed bytes;
- salt bytes;
- frozen commitment SHA-256;
- derived 64-bit PRNG master.

Reveal artifact:
- bytes = 1,090
- SHA-256 =
  `b6d1a5f7e23a43dc62439135d065283fa8841a5b07b0f535b4b28d591f2c5f53`

The secret bytes are now intentionally public under the frozen post-seal reveal
rule. Historical V1 secrets remain unrevealed and are not part of D183.

## Deterministic reproducibility

Using only the revealed V2 material and the committed V2 generator adapter:

Batch A:
- commitment =
  `2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007`;
- derived PRNG master = `0x726B9702EBD0757F`;
- regenerated visible SHA =
  `d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830`;
- regenerated truth SHA =
  `e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712`.

Batch B:
- commitment =
  `07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95`;
- derived PRNG master = `0x0A46084F38BA9BCE`;
- regenerated visible SHA =
  `3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d`;
- regenerated truth SHA =
  `688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff`.

Both regenerated visible/truth hashes exactly match the D180 hashes sealed before
controller execution and before reveal. Each batch regenerates 448 episodes,
112 pair checks and nuisance balanced accuracy 0.5.

## Seal-order proof

D183 verifies the committed D181 analysis-input manifest SHA:
`de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2`.

The reveal authority commit is D182 `89c4769`, which occurs after:
1. D180 generation seals;
2. D181 A/B raw run-output seals;
3. D181 analysis-input seal;
4. D182 independent sealed-execution acceptance.

Therefore reveal ordering satisfies Protocol V2.

## Scope

- no controller rerun;
- no S80 recall/route/bootstrap/continuation/dominance/winner analysis;
- no new secret generation;
- no V1 secret reveal;
- no frozen policy/source change.

## Exact next

Commit/push D183. Then perform a fresh independent D184 reveal/reproducibility
review from the committed checkpoint. S80 remains CLOSED until that review and a
separate lifecycle decision.

Evidence:
- `manifests/d183-v2-secret-reveal/reveal.json`
- `manifests/d183-v2-secret-reveal/verify_reveal.py`
- `manifests/d183-v2-secret-reveal/reveal-verification.json`
