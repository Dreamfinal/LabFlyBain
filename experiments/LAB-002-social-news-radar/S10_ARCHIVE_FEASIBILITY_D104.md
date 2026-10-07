# D-104 — Unauthenticated archive access blocked; entitlement/history unverified

Date: 2026-10-07, Asia/Bangkok. Base: `3967871fe3fd79051a4854a196e2ba31ed298294`.

**LAB-002 remains S10 / LAB_READY / UNFROZEN. A5 remains S99.**

The first D-102/D-103 prerequisite did not pass. Both documented public v2
hosts rejected the four unauthenticated archive requests. No historical events were
downloaded, no replay proof was produced, and no 48-hour window or semantic
labels were opened. This is a blocker checkpoint, not a freeze-readiness result.

## Observed access evidence

The probe declaration was written at **09:41:44.738259 +07:00** before request 1
started at 09:41:44.739086. The four requests finished by 09:41:48.553532.
The immutable declaration pins the diagnostic source SHA-256, exact methods,
filters and sequence bounds. No key, account, trial, credits or payment was used.

| Host | Request | Result |
|---|---|---|
| jetstream.us-east.bsky.network | POST planSnapshot | HTTP 401 |
| jetstream.us-east.bsky.network | GET listSegments?limit=1 | HTTP 401 |
| jetstream.us-west.bsky.network | POST planSnapshot | HTTP 401 |
| jetstream.us-west.bsky.network | GET listSegments?limit=1 | HTTP 401 |

Both POST requests used `afterSeq=0`, `beforeSeq=4096` and the collections
`app.bsky.feed.post` / `app.bsky.feed.repost`. `kinds` and DID filters were omitted,
preserving the marker-safe default. This is a bounded first-range planning
attempt, not a declaration of the recent 48-hour development window. There was
no download attempt after planning was rejected, no retry and no live tail.

All four responses are untruncated 37-byte JSON errors:
`{"error":"invalid bearer credential"}`. Each body has SHA-256
`3abfa522772c664c8b3a982e621275462523acf065342c86767c86b5ba70e6b0`.
Each response advertises `WWW-Authenticate: Bearer`. There are no transport
exceptions. Original bodies, headers, timestamps and per-request receipts are
retained externally, not copied into Git.

A presence-only check of the documented `JETSTREAM_API_KEY` variable in Process
and User scopes was false in both. No secret values or unrelated credential
stores were inspected. This does not claim that the owner has no key elsewhere.

The official [usage documentation](https://bsky.network/docs/jetstream-replay/)
requires API-key authentication for replay/snapshots and meters downloaded bytes.
This agrees with the observed rejection. **Authentication/metering does not
prove a paid service.** A qualifying public zero-dollar entitlement, allowance,
48-hour download volume and reproduction cost remain unverified. No account
was created, login performed or key generated.

## Separate scientific limitation: compaction

Official upstream was pinned to
`8facdb4daab7fe5ce273f5f182f6eb0136054eb4` before the probe. The retained
[design Section 3.3](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/docs/README.md#33-record-updatesdeletions-account-deletions-and-compaction)
describes latest-record retention, physical removal of superseded create/update
rows, and default 4-hour steady-state compaction. Tombstone/marker retention and
stable sequence/witness envelopes do not preserve removed record payloads.
Sealed files can be rewritten with new checksums.

The following is an inference from that documented mechanism, not an observed
historical-data test: if a create at seq 10 is deleted at seq 20 and compaction
removes the create, a later bounded request ending at seq 15 cannot reconstruct
the evidence that existed at seq 10. A sequence bound excludes the later marker
but cannot restore the missing payload. Event survival can therefore depend on
events after the requested historical prefix. Pinning an ETag or local hash
after compaction gives reproducibility of surviving bytes, not original
prefix completeness.

D-102 requires first-observed causal history including create/update/delete and
account/sync effects. A current-state backfill cannot be silently substituted.
Actual public-host compaction watermarks, retained generations, historical
version coverage and any eligible un-compacted 48-hour range were **not observed**
because access was rejected. D-104 therefore records this as a documented
retention incompatibility requiring resolution/proof, not as an empirical claim
that every event in every public 48-hour interval is missing.

## Boundary and verification

- Mandatory startup completed from repository truth; HEAD and fetched
  origin/main were both the D-103 base, divergence 0/0.
- All 9 D-103 startup artifact pins matched before checkpoint edits.
- Seven preexisting unrelated untracked files were pinned and preserved.
- Existing source, tests, requirements, D-094 through D-103 evidence and A5
  were not changed. The new standalone diagnostic is not a replay or radar.
- Existing social-radar suite: 89 tests PASS. Probe receipts pass offline
  declaration, exact-request, timestamp, body-hash and rejection checks.
- Internal read-only technical review is recorded separately; it does not
  constitute Rex/GPT freeze approval or establish historical replay causality.

The checkpoint/catalog pin reproducible diagnostic source and all retained
external evidence. Raw HTTP/document bytes live in:

`C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/lab002-d104-archive-feasibility/`

## Stop and exact next recommendation

Respect the owner's archive-feasibility stop rule. Steps 2–9 remain NOT_RUN:
historical replay proof, 48-hour declaration/materialization, supply sizing,
cluster/encoder/rubric predeclarations, blind reference, joint metrics and
freeze-readiness assessment. No Code/Fly, locked evaluation, new source,
gate relaxation, Protocol V1 freeze or S20 is opened.

Return this checkpoint for independent Rex/GPT prerequisite review. Before
resuming the same strategy, establish both (1) a qualifying zero-dollar archive
credential/allowance without paid trial/credits and (2) an explicit retained
historical-generation contract that meets strict prefix causality despite
compaction. A key alone resolves neither the cost proof nor the history issue.
Then prove one small bounded archive download, deterministic sequence/witness
replay and prefix invariance before declaring the deterministic recent fully
sealed 48-hour development-only window. If the provider cannot satisfy these
conditions, report infeasibility to the owner for an explicit strategy decision;
do not choose an alternate source, mutable snapshot or semantic shortcut.

Reproduce the unauthenticated access diagnostic with a **new external directory**:

```powershell
& "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe" experiments/LAB-002-social-news-radar/probe_archive_access_d104.py --output <NEW_EXTERNAL_DIRECTORY>
```

Network status/times may change; original response hashes are verified from
retained files rather than by claiming a new request reproduces the same result.
