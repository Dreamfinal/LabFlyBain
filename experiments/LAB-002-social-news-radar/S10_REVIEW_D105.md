# D-105 — Independent review of D-104 archive prerequisite blocker

Date: 2026-10-07, Asia/Bangkok.
Reviewed commit: `1bf9e95fcfc0abe1137cea5a1a85193c799adf8f`.
Base D-103: `3967871fe3fd79051a4854a196e2ba31ed298294`.

**Verdict: ACCEPT D-104 as a valid blocker checkpoint. Remain S10 / LAB_READY / UNFROZEN.**

D-104 obeyed the stop rule: it did not open a 48h window, semantic labels,
supply sizing, Code/Fly work, locked evaluation, Protocol V1 freeze or S20.

## 1. Authentication finding — accepted, but not a cost failure

D-104 observed HTTP 401 `invalid bearer credential` for `planSnapshot` and
`listSegments` on both hosted v2 endpoints with no key. This is consistent with
the published hosted replay documentation: archive HTTP calls require an API key.

The cost interpretation needs one refinement. Upstream Jetstream documentation at
the pinned code line describes the hosted service as **free**. Therefore D-104's
`zero_dollar_archive_entitlement = UNVERIFIED` is conservative and acceptable,
but the 401 must not be upgraded to evidence that hosted replay is paid.

Before use, still prove the practical key path: no paid trial, credits or payment
commitment, and enough published byte allowance for the bounded experiment.

## 2. Causal-history finding — accepted and elevated to the primary blocker

Pinned/current upstream documentation states:

- only the latest version of a record is stored;
- full record history is not stored;
- updates replace the earlier record;
- compaction rewrites sealed segments and physically removes superseded
  create/update rows;
- steady-state compaction defaults to 4h.

That is incompatible with D-102 strict-prefix first-observed semantics unless an
additional retained-history mechanism is exposed to consumers.

Example: if a create at seq 10 is later updated/deleted at seq 20 and compaction
removes the seq-10 payload, a later request bounded to `beforeSeq=15` cannot
reconstruct what the radar could have seen at seq 10. Seq/witness envelopes,
stable block topology and ETags only pin the surviving generation.

D-105 searched the public replay surface and upstream implementation notes. It
found current-generation pinning/checksums and operator backup-generation design,
but no documented public consumer selector for a pre-compaction generation.
Backup retention is disaster-recovery/operator infrastructure, not proof that a
hosted replay client can retrieve old superseded payloads.

Therefore:

> **Do not spend the next block downloading 48h after obtaining a key. A key
> resolves authentication, not strict-prefix causal history.**

## 3. D-104 implementation/review hygiene

Accepted:
- one bounded four-request unauthenticated probe;
- declaration before requests;
- no retries after the declared rejection boundary;
- no raw historical content in Git;
- existing 89-test regression suite passed;
- D-103 evidence preserved;
- unrelated untracked work stayed outside the commit;
- the report distinguishes observed 401 evidence from the compaction inference.

The .gitattributes change is scoped to exact-byte handling for the D-104 evidence
and is not a scientific protocol change.

## 4. Decision

Stay S10. D-102 historical-replay-first is **blocked on source semantics**, not
just credentials.

The hosted archive is not accepted as the 48h scientific arena unless an explicit
public/provider contract establishes complete pre-compaction event history or a
consumer-accessible retained generation that makes strict-prefix replay possible.

Current evidence is sufficient to avoid a blind 48h download experiment.

## 5. Exact next block

The next Codex block is research/planning evidence only:

1. Verify API-key creation and byte allowance are genuinely zero-dollar with no
   paid trial/credits/payment commitment.
2. Seek explicit documentation/provider evidence for public retrieval of
   pre-compaction generations or otherwise complete first-observed event history.
3. If absent, mark Bluesky-hosted Jetstream v2 incompatible with D-102's exact
   strict-prefix 48h replay.
4. Survey **at most two** alternate zero-dollar historical source candidates.
   Each candidate must be judged before data acquisition on:
   - immutable historical event payload availability;
   - original causal order / first-observed time;
   - deterministic 48h window pinning;
   - reproducibility and public access;
   - no LLM/semantic oracle before the radar.
5. Return an owner decision matrix with three lanes:
   - Jetstream only if a qualifying retained-history contract is found;
   - best alternate historical source if one qualifies;
   - prospective first-observed capture fallback.

Do not switch source, open labels, download a semantic development set, tune
Code/Fly, weaken causality, freeze V1 or enter S20 in this block.
