# D-178 — Independent review of D177 V2 manifest-label correction

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Reviewed commit: `3ac3dd5`
Correction commit: `c4a241b`

## Verdict

**PASS — ACCEPT D177 CORRECTION.**

D178 independently reviewed the D177 correction from a clean detached checkout without using D177's relabel helper as the source of truth.

## Independent scope audit

Scientific diff from accepted V2 implementation `bd8e607` to correction commit `c4a241b` is exactly:
- `src/lab002_s70_v2.py`
- `tests/synthetic_attention_s70_v2/test_protocol_v2.py`

No post-correction `src/scripts/tests/data` drift exists through D177 evidence commit `3ac3dd5`.

## Independent metadata / byte reconstruction

D178 regenerates the full deterministic dummy V2 batch directly from the frozen S20 generator and historical V1 `build_material()`.

It then manually applies the expected V2 metadata rule without importing the D177 relabel helper.

Results:
- episodes = 448
- visible SHA-256 = `60c9f4adeec72041a602614a187703b0fcb8140de74f64963ca343282e9a9fab`
- truth SHA-256 = `1a83a2db63a5789645d06a896158d701928aa221f972b7fb6dcc0a685bb37386`
- inherited manifest IDs = V1 / V1
- independently corrected IDs = V2 / V2

These hashes exactly match D177 evidence.

## Frozen policy / runtime review

D178 checks D177's clean DEV probe against frozen D150/D155 per-episode action hashes for ordinals 0,1,223,447.

- Code9 hashes match frozen evidence
- Fly1 hashes match frozen evidence
- CPU scope = 0.1 / 600.0 / 0.1
- D177 probe errors = []
- D177 probe verdict = PASS

Thus the correction does not alter frozen Code/Fly execution behavior.

## Custody boundary

D175 commitments remain unchanged and valid.

No V2 locked batch has been generated. Secrets remain unrevealed. D175 plan remains blocked because it pins pre-correction source.

## Disposition

**D178 accepts D177.**

Exact next: freeze a replacement one-pass V2 generation/execution plan that:
- references correction commit `c4a241b`;
- retains the existing D175 commitments;
- preserves all D175 scientific/execution rules;
- remains generation=false until the replacement plan is committed/pushed.

Only after that replacement plan is remotely frozen may V2 A/B generation begin.
