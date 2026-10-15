# D-183 — V2 post-seal reveal/reproducibility

D182 commit `89c4769` independently accepted D181 generation/run/analysis
seals before reveal.

D183 publishes the retained D175 V2 seed/salt material and verifies:
- commitment recomputation A/B;
- PRNG-master derivation A/B;
- deterministic regeneration 448/448 episodes per batch;
- exact D180 visible/truth hashes;
- D181 analysis-input seal unchanged.

Reveal verification verdict: PASS_REVEAL_AND_REGENERATION, errors=[].

No controller rerun and no S80 quality/inference metric is computed.

Reveal artifact:
- bytes 1,090
- SHA b6d1a5f7e23a43dc62439135d065283fa8841a5b07b0f535b4b28d591f2c5f53

Exact next: commit/push D183, then fresh independent D184 review before S80.
