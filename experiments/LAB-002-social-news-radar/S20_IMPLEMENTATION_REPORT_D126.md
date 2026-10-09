# LAB-002 S20 implementation report — D126

Date: 2026-10-09 (Asia/Bangkok)
Protocol: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`
Canonical state: **S20 / EXPERIMENT_LOCKED**; A5 remains **S99 / ARCHIVED**.

## Verdict

**S20 EXIT CANDIDATE.** Gate 1 and Gate 2 pass. Stop here for independent
Rex/GPT review; this checkpoint does not transition to S30.

## Implementation

Implemented the frozen addressed SplitMix64 generator, seven family recipes,
paired drop masks and background noise; strict canonical seven-field tape
encoder; prefix evaluator and evaluator-only sidecars; private eight-token
ledgers, action scoring and one-row-at-a-time two-consumer replay. No Code or
Fly policy was implemented or run.

Runtime is CPython 3.14.4. S20 code uses only the Python standard library.
Source, CLI and executable conformance-test hashes were pinned before corpus
generation in `manifests/s20-implementation/implementation-pins.json`.
The pin records `src/lab002_synthetic_s20.py` SHA-256
`559a7e2dff4dc952882337c8f16f0ab8d9cc8368f9a04e1de9045c6de54cf683` and pins
the implementation interpreter and test suite.

## Gate 1 — PASS

- All 10 D125 frozen Git blobs match their pinned SHA-256, size and Git blob
  identity at source commit `badde387b315dae7c9f3fed7f7829582e21cb2b6`.
- S20 executable conformance tests: **13/13 PASS**; frozen D124 contract
  tests: **22/22 PASS**.
- Checks cover addressed PRNG and bounded vectors, family recipes and
  witnesses, target/decoy pairing, F5/F7 co-occurrence, post-drop F6 witnesses,
  canonical wire validation and hashes, identity uniqueness and sidecar joins,
  evaluator isolation, deterministic replay, quota resets/conservation, and
  fail-closed invalid generation.

## Gate 2 — PASS

Generated the fixed DEVELOPMENT split using master seed
`0x00000000D118D001` and family-major episode addresses, then applied the
frozen family-255 Fisher-Yates presentation order:

- **448 episodes**, each with **256 rows** (**114,688 rows** total).
- Per family: 16 positive targets, 16 paired decoys, and 32 background
  negatives; totals are 112, 112, and 224 respectively.
- **448/448** episode identities are unique. Target witnesses were verified
  at their earliest sufficient prefixes; paired decoys and background
  negatives have no assigned-family witness.
- All 112 pairs pass nuisance checks. The measured maximum one-column
  balanced accuracy across the audited nuisance scalars is **0.50**.
- A full regeneration matched all 448 tape hashes and both complete output
  byte streams.

The local-only generated corpus is under
`data/processed/lab002_s20_dev/` (ignored by Git per `data/README.md`). The
contestant-facing file contains only observation rows:

- `contestant/observations.jsonl` — 24,371,638 bytes; SHA-256
  `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0`.
- `contestant/manifest.json` — per-presentation tape hashes without episode
  identities or truth.
- `evaluator/truth-sidecar.jsonl` — 898,894 bytes; SHA-256
  `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d`.
- `evaluator/manifest.json` — separate evaluator-only split and source
  provenance.

The local corpus payloads are not committed. The checkpoint pins both files,
their separate manifests, sizes and hashes.

## Verification

Final fresh regression results on CPython 3.14.4:

| Suite | Result |
|---|---:|
| S20 implementation | 13/13 PASS |
| D124 frozen contract | 22/22 PASS |
| D122 contract | 16/16 PASS |
| D120 contract | 9/9 PASS |
| D118 fixtures | 3/3 PASS |
| D108 mechanics | 13/13 PASS |
| Social-radar regressions | 89/89 PASS |
| **Total** | **165/165 PASS** |

The D126 journal records the exact commands. Frozen protocol files were not
modified. Pre-existing untracked `docs/`, `third_party/`, `translations/`,
and `journal/2026-10-06-s40-b5-technical-vr-smoke.md` remain untouched and
unstaged. `data/processed/` remains local-only.

No locked seed or dataset was generated; no comparative benchmark, contestant
policy, social raw content, FlyWire material, or A5 change was involved. This
is engineering conformance evidence only and makes no real-news or winner
claim.
