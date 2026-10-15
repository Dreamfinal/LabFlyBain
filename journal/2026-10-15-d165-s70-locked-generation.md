# D-165 — Locked A/B generation seal

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING

After D164 was pushed, locked A and B were generated exactly once from the
precommitted external evaluator secrets.

A visible SHA:
3902d93ed8102344ef8d97f6d17d3bb76fbbdd2a34abbd08e48d8983725887d9
A truth SHA:
c4c62df9c997134e6859a868dbae120daa66b523cf0dc1a1c629cc92e7991658

B visible SHA:
63e04289e4a03c292ffd818ebcb2ae0a162580ceaaf461f73dbab6a204786138
B truth SHA:
c5c0732ee3f8eece23b424d3dc7c0d87c292dfa64514031670d5569fbc1b8d78

Both batches have 448 episodes, 114,688 rows, 112 pair checks and max nuisance
balanced accuracy 0.5.

Independent generation-seal verifier PASS/errors=[] and confirms commitments
against external custody without emitting secret/master bytes.

No controller execution has started. No locked outcome was analyzed.

Exact next: commit/push D165, then run frozen Code9/Fly1 once per batch and seal
raw output hashes before reveal.
