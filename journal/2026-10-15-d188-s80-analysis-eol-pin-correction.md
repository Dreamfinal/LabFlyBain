# D-188 — S80 analysis EOL pin correction

D187 scientific recomputation matched D186 but blocked on checkout-byte EOL.

D188 adds one exact .gitattributes rule:

experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/analysis.json text eol=lf

Current worktree D186 analysis SHA remains:
050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c

No scientific source, sealed data, result value, bootstrap result, family result
or continuation disposition changes.

Exact next: commit/push D188 and run a fresh detached independent review.
