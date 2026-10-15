# D-166 — S70 locked execution INVALID on hard CPU ceiling

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Frozen plan: D164 / `e6766cc`
Generation seals: D165 / `f516289`

## Verdict

**INVALID — locked condition-A execution breached the frozen child CPU hard
ceiling. The D164 one-pass authority is consumed and MUST NOT be retried.**

After D165 generation seals were committed/pushed, the first and only authorized
locked execution attempt began on batch A using frozen Code9/Fly1.

The attempt terminated with:

`EPISODE_CPU_LIMIT_EXCEEDED:0.109375s`

against the frozen per-policy/configuration/episode hard ceiling:

`0.100000s`

The exception arose from the Code future in the shared pair execution, so the
failing policy is frozen **Code-9**.

Protocol V1 explicitly classifies any hard resource-ceiling violation as
**INVALID**. This is different from coarse CPU timer qualification: an
unqualified timer only forbids comparative speed claims, while a measured hard
ceiling breach invalidates the locked execution.

## Atomic-output boundary

The S70 runner writes the accepted raw run artifact only after the full batch
returns successfully. Because batch A failed before completion:

- A raw accepted output: ABSENT
- A output seal: ABSENT
- B raw output: ABSENT
- B output seal: ABSENT
- B controller execution: NOT STARTED

No partial scientific output is accepted for analysis.

The exact failing episode ordinal is unavailable because no accepted atomic run
artifact was written; D166 does not infer or reconstruct it post hoc.

## Frozen no-rerun rule

D164 predeclares:
- `one_pass_only = true`
- `manual_rerun_prohibited = true`
- child CPU hard ceiling = 0.100 s

Therefore D166 does not retry A, does not continue with B, does not change the
ceiling, and does not tune or replace either contestant.

A same-plan rerun is not authorized.

## Custody / analysis boundary

The valid D165 locked generation seals remain preserved.

Seed/salt and derived PRNG masters remain unrevealed because successful
tape/output/analysis-input sealing prerequisites for reveal were not completed.

No locked recall, route, continuation, dominance or winner metric was computed.
S80 analysis is not opened.

## Exact next

Preserve D166 and perform a fresh independent failure review.

Canonical state remains S70 / RUNNING, incomplete/invalid. S80 remains CLOSED.
Any future execution attempt would require a **new explicit owner decision and
new versioned run/protocol authority**; it cannot silently reuse D164's consumed
one-pass authority.
