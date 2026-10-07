# D-104 — Bounded public archive feasibility stopped at authentication

Date: 2026-10-07, Asia/Bangkok. Base commit:
`3967871fe3fd79051a4854a196e2ba31ed298294`.
State before/after: **LAB-002 S10 / LAB_READY / UNFROZEN**; A5 S99 unchanged.

## Scope and startup

Owner authorized D102+D103 prerequisites in order, with an explicit stop/report
rule if archive feasibility blocks. Read AGENTS/current_state/ROADMAP/state
machine/charter/decisions and the referenced D101–D103 report, plan, JSON,
journal and checkpoint artifacts. Read-only investigator corroborated startup
constraints from repository truth. Its internal audit is not Rex freeze approval.

Local HEAD equaled fetched origin/main at the base, divergence 0/0. All nine
D103 startup artifact pins matched before doc edits. Seven unrelated untracked
files under docs/, translations/, third_party/ and the VR smoke journal were
preserved and excluded from staging. Direct shell/files were used because
Serena/RDC were not exposed in this Codex session. No canonical Staff transition
was requested; no historical Rex identity was inherited from external memory.

## Source evidence and actual probe

Pinned official GitHub main to upstream SHA
`8facdb4daab7fe5ce273f5f182f6eb0136054eb4`, then retained exact design, README,
options and four archive lexicons. Retained published usage/replay HTML with
retrieval receipts. Documentation identifies unnumbered east/west as public v2
and API-key authentication for archive HTTP. Metering is bytes, not proof of a
paid entitlement. No account creation, key generation or authenticated request.

New `probe_archive_access_d104.py` declares methods, source hash, seq bounds,
collections, no credentials, four-request cap, no retries, 10s per request and
1MiB response cap before any request. POST planSnapshot uses (0,4096], posts and
reposts, no kinds/DID filter; GET listSegments has limit=1. Both requests were
sent once to each documented v2 host. No segment/block or live request followed.

Command from repository:

```powershell
& "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe" experiments/LAB-002-social-news-radar/probe_archive_access_d104.py --output "C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\lab002-d104-archive-feasibility\public-access-probe"
```

Preprobe declaration: 09:41:44.738259 +07:00; first request started
09:41:44.739086; final request finished 09:41:48.553532. Actual result:
HTTP401 x4, `invalid bearer credential`, each 37 bytes and SHA-256
`3abfa522772c664c8b3a982e621275462523acf065342c86767c86b5ba70e6b0`.
No truncation or transport exception; all originals retained externally.
Presence-only checks of the documented JETSTREAM_API_KEY in Process/User were
false; no value or unrelated credential store was read. Entitlement/cost and
historical access remain unproven, not inferred as paid or unavailable to everyone.

## Causal-retention finding and stopping boundary

Pinned design Section3.3 documents latest-record-only retention and physical
compaction of superseded create/update rows (default cadence4h). Logical
inference: later deletions/updates can remove a payload inside an earlier seq
prefix, so seq bounds and stable envelopes alone cannot recover first-observed
history. Local hashes preserve downloaded generations but cannot restore missing
versions. Actual public watermarks/generations/history were not observed.

Report this separately from authentication and zero-dollar eligibility.
Do not treat current-state AppView/backfill as causal history. Respect the
owner stop rule: no replay implementation/proof, 48h declaration/download,
supply sizing, new clustering/encoder/rubric predeclarations, labels, joint
metrics, Code/Fly, locked data, freeze or S20. Existing D094–D103/A5 evidence
stays immutable. No new source or strategy was substituted.

## Verification and handoff

Existing social-radar unittest suite PASS:89 (root run0.294s; independent
startup investigator also ran unchanged89,0.291s). This validates regression
behavior, not archive access/causality. Offline evidence verification checks
declaration/source hash, lexicon methods, exact request bodies/filters,
chronology, response headers, hashes and original protected files. New response
directories refuse overwrite and remain outside Git. A read-only reviewer
checks the source feasibility conclusion and its evidentiary limits; its
receipt is internal technical review, not Rex/GPT freeze approval.

Files added: standalone bounded access diagnostic, D104 report, this journal,
aggregate access results, external catalog and checkpoint. Append D104 decision,
update current_state and exact-byte attributes. No existing runtime/test,
requirements, protocol draft, labels or experiment parameters changed.

Next: independent Rex/GPT review of this blocker checkpoint. Establish qualifying
zero-dollar archive credential/allowance AND strict-prefix retained-history
coverage before resuming the same small bounded download/replay prerequisite.
If infeasible, the owner must decide strategy. Do not automatically switch
source, self-host, accept a current-state snapshot or introduce semantic help.

External evidence:
`C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/lab002-d104-archive-feasibility/`.
The checkpoint pins all committed deliverables and the external catalog.
Git push outcome is recorded only after actual remote verification in external
memory; this journal does not pre-claim a commit/push SHA.
