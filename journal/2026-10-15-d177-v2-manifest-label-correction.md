# D-177 — V2 manifest-label correction

D176 blocked locked generation before any batch existed because inherited V1
materialization would write V1 protocol IDs inside V2 manifests.

D177 correction commit: `c4a241b`.

Correction is metadata-only:
- copy visible/evaluator manifests after inherited materialization;
- change only both protocol_id fields to V2.

Clean validation:
- V2 tests 6/6 PASS;
- full dummy 448-episode metadata/byte proof PASS;
- visible/truth bytes identical before/after relabel;
- deterministic regeneration 448/448;
- DEV AppContainer action probe 0,1,223,447 PASS;
- CPU scope 0.1 / 600 / 0.1;
- frozen Code9/Fly1 actions unchanged.

No V2 locked batch exists. D175 commitments remain secret/valid. D175 plan stays
blocked because it pins bd8e607.

Exact next: D178 independent review, then replacement plan if accepted.
