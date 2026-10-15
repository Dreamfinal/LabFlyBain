# D-176 — V2 pre-generation manifest-label blocker

D175 was already pushed. Before generation, audit found that V2
`generate_locked_material()` calls historical V1 `build_material()`, whose
visible and evaluator manifests hard-code Protocol V1.

No V2 locked batch exists. External custody contains only the D175 secret A/B
files. Commitments remain valid; no outcomes were seen.

Disposition: BLOCK generation. D175 plan must not execute.

Next: V2-local protocol-label correction + tests + independent review +
replacement plan. Same D175 commitments may be retained because generation has
not begun and commitment derivation is unchanged.
