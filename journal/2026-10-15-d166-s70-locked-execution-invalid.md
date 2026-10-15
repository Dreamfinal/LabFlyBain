# D-166 — S70 locked execution hard-ceiling failure

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING

D165 generation seals were already pushed. The first authorized locked
condition-A execution attempt began on batch A with frozen Code9/Fly1.

Process exited 1 after 166.06 seconds.

Failure:
`lab002_synthetic_isolation.ChildFailure:
EPISODE_CPU_LIMIT_EXCEEDED:0.109375s`

Frozen child CPU ceiling: 0.100000 s.

The failing future is the Code future, hence frozen Code9 breached the hard
ceiling. Protocol V1 disposition is INVALID.

No accepted atomic A run output/seal exists. B was not started and has no
output/seal. No retry was performed. D164 says one_pass_only and
manual_rerun_prohibited.

Secrets remain unrevealed. No S80 analysis or locked quality comparison was
performed.

Exact next: independent D166 failure review. No automatic retry or S80
transition.
