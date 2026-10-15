# D-177 — Protocol V2 manifest-label correction

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Correction commit: `c4a241b`
Blocker: D176 / `4dae7ec`

## Verdict

**CORRECTION VALIDATED — fresh independent review required before replacement plan.**

D177 fixes only the V2 locked-corpus manifest protocol labels discovered by
D176. Historical V1 materialization remains unchanged.

## Correction

After inherited V1 `build_material()` returns, V2 now copies the contestant
and evaluator manifest dictionaries and sets only:

`protocol_id = LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2`

The visible observation bytes, evaluator truth bytes, episode hashes, generator
draws, quality checks, commitment/PRNG derivation, policies and execution path
are untouched.

## Clean conformance

From detached clean commit `c4a241b` under pinned CPython 3.14.4:

- V2 tests: **6/6 PASS**
- full dummy locked generation: 448 episodes
- pair checks: 112
- max one-column nuisance BA: 0.5
- deterministic regeneration: 448/448
- both contestant/evaluator manifest protocol IDs = V2

A dedicated metadata/byte proof compares the inherited V1 material dictionary
with the V2 relabeled copy from the same full dummy batch:

- visible bytes identical = true
- truth bytes identical = true
- inherited manifest labels = V1 / V1
- corrected manifest labels = V2 / V2
- every other manifest field identical
- visible SHA-256 =
  `60c9f4adeec72041a602614a187703b0fcb8140de74f64963ca343282e9a9fab`
- truth SHA-256 =
  `1a83a2db63a5789645d06a896158d701928aa221f972b7fb6dcc0a685bb37386`

## Frozen execution semantics

A clean DEV-only real AppContainer probe replays ordinals 0,1,223,447 through
the corrected commit.

Results:
- frozen Code9 action hashes match;
- frozen Fly1 action hashes match;
- input parity passes;
- CPU scope before/inside/after = 0.1 / 600.0 / 0.1 seconds;
- one-core/AppContainer/no-capability rules remain unchanged;
- errors = [];
- verdict = PASS.

The source diff from accepted V2 implementation changes generation metadata
handling only; frozen Code/Fly/S60/V1 source is unchanged.

## Custody / D175 disposition

No V2 locked batch has been generated. D175 commitments and external secrets
remain valid and unrevealed because:
- both observed generation invocations failed in preflight before secret or
  generator use;
- no batch/outcome exists;
- the correction does not alter V2 commitment or PRNG-master derivation.

The **D175 plan remains blocked** because it pins pre-correction implementation
commit `bd8e607`.

## Exact next

Perform fresh independent D178 review of D177 from a clean committed checkout.
If accepted, freeze a replacement V2 generation/execution plan referencing
`c4a241b` while retaining the still-secret D175 commitments. Only after that
replacement plan is committed/pushed may fresh V2 A/B generation begin.
