# D-097 — bounded S10 source, clock, clustering and reference repair

Date: 2026-10-07, Asia/Bangkok. Base: `f99edf9c9f03b5893a4d04dd319cdbb698c27df3`.
**LAB-002 remains S10 / LAB_READY / UNFROZEN.** A5 remains archived at S99.
This is development evidence, with no Code/Fly implementation, contestant
benchmark, locked capture or Protocol V1 freeze.

## Disposition

The canonical v1-compatible cursor path and captured local decision clock are
implemented and reproducible. Broad/generic URL and text anchors are guarded;
already-observed quote context reaches the blind packet with causal/version
proof. Source cross-review findings were fixed before new judging.

Fresh conservative population-weighted pair precision is **76.4960%** against
the unchanged **90%** proposal. Even treating all UNCERTAIN as SAME gives
**78.7841%**. Clustering still fails robustly; no rule was tuned after these
labels. Primary connected-wall coverage also remains below its 99% proposal.

The reference redesign is a bounded all-member social surface, preserving
single-source potential stories. Its actual issuer roster, story volume and
durations remain unresolved. The illustrative domain probe exceeds the proposed
review cap. No S10 exit is established.

## Source and clock evidence

The accepted new pair is `primary-corrected` / `shadow-corrected` in the external
D-097 stage. Both use `wss://jetstream.us-east.bsky.network/subscribe`,
post/repost collection filters, CPython 3.14.4, and a 210-second bound. Primary
schedules reconnects every 60 seconds; shadow uses 3,600 seconds and has none
inside the window. Source/config/runtime pins were recorded before launch.
Acquisition: 2026-10-06 19:08:53–19:12:23 UTC (2026-10-07 Bangkok).

| Observation | Primary | Shadow |
|---|---:|---:|
| Archived events | 20,661 | 20,655 |
| Scheduled reconnects | 3 | 0 |
| Exact inclusive redelivery frames | 3 | 0 |
| Resume catch-up observations | 3 | 0 |
| Connected fraction, full wall denominator | 97.4758% | 99.3858% |
| Common cursor-range unique commits | 20,544 | 20,544 |
| Differential missing commits | 0 | 0 |

The primary **fails the unchanged proposed 99% connected-wall gate**. The
zero differential gap is a bounded same-source observation, not a substitute
for that gate and not upstream completeness. An independent archive checker
verified file/frame pins, offsets, receive order, cursor/redelivery/resume
identity and persisted high-water state. It made no cursor-contiguity assumption.

Decision recency, rolling account windows, buckets and first-observed route-time
basis use captured `received_monotonic_ns`. Provider `cursor` aligns source
order/resume and the same-source comparator; `time_us` is retained metadata.
Comparator domain is explicitly `provider_cursor`; independent process-local
receive clocks are never used to align subscriptions.

Canonical manifest replay rejects missing, negative, bool/string/float cursor
values, cursor/frame mismatch, cursor regression or reuse for different bytes.
Exact repeated operations remain idempotent. Distinct revision/cursor operations
are not collapsed by the clustering fallback fingerprint. An explicit
`decision_clock` requires an explicit unit domain.

The official [v1 contract](https://github.com/bluesky-social/jetstream/blob/main/docs/README.md)
and [current package documentation](https://github.com/bluesky-social/bsky/blob/main/packages/jetstream/README.md)
were checked: cursor resume is inclusive and instance-local, filtered sequences
need not be contiguous, and v1 may clamp a cursor below its retained floor.
Correlated provider loss and old-floor loss remain **UNKNOWN**. Archives are
flushed; there is no fsync crash-durability claim. No v2 migration was selected.

## Guarded deterministic clustering

The development candidate uses URL shape only to reject root/home, generic
section/index/tag/search, profile/channel and generic terminal paths as decisive
anchors. URLs remain visible evidence; no link following is performed.

Informative exact text requires at least three distinct non-generic tokens,
or at least two with a number/cashtag/non-generic hashtag marker. The same
information check gates lexical fallback, preventing a rejected generic exact
phrase from merging through Jaccard. Specific URLs and valid observed quote
targets may still identify short commentary. Lexical fallback remains bounded,
deterministic, weighted Jaccard 0.75 / 1,800 seconds / 64 candidates.
These are development values, fixed before D-097 labels, not frozen V1 choices.

A quote target must already be active, match the quoted target CID/version,
and precede the assignment in causal event order and local clock. Packets contain
the saved snapshot and provenance; mismatched/unobserved versions provide no
target anchor/context. There is no future hydration, AppView fetch, embedding
or LLM in the clustering front end.

Final canonical v5 replays have byte-identical assignments, documents, blind
packets and hidden maps; count-only aggregates match. They contain 6,153 original
cards, 6,072 clusters, 18 quote-context documents and 8 quote-context packet views.
Original singleton-cluster rate is 99.0613%; this is not a recall measurement.

## Fresh blinded development re-audit

The fixed seed is `d097-v1`. Every stratum contributes 32 hash-reservoir pairs,
and 64 cross-cluster retrieval pairs are diagnostic, for 160 pairs/pass.
Two fresh same-model Luna-high contexts per pass receive fixed alternating
pair-only shards. No tools/network/hidden map are available to judges; accepted
traces record zero tool items. Seven disagreements are resolved in a fresh
adjudication context, with zero unresolved IDs.

| Stratum | Pair population | SAME | DIFFERENT | UNCERTAIN | Conservative precision |
|---|---:|---:|---:|---:|---:|
| Exact normalized text | 1,767 | 26 | 3 | 3 | 81.25% |
| Shared URL | 1,830 | 16 | 16 | 0 | 50.00% |
| Other | 3,643 | 28 | 4 | 0 | 87.50% |

The weighted denominator is 7,240 pairs. The project estimate independently
reconstructs from the population weights and final labels to
`0.7649602900552486`; the all-UNCERTAIN-SAME counterfactual is
`0.7878409875690607`. Per-stratum Wilson intervals are saved in the receipt;
no pooled binomial confidence interval or representative all-stream claim is made.

One initial pass-A shard returned 81 rows for 80 IDs, including a duplicate and
mistyped ID. Its entire output was excluded before scoring. The first complete
replacement judged the identical packet and rubric with stricter ID/count schema
validation. No partial labels were stitched and no replacement was selected
for its score. Failed/accepted traces, prompt/schema hashes and receipts remain
external.

Failure diagnostics:

- URL DIFFERENT pairs: eight shared recurring science/template/hashtag resources,
  seven ongoing radio/broadcast station pages, and one broad product-category
  page. A deep path can still identify a repeating surface rather than an
  individual event; URL-shape guards remain insufficient.
- Exact stratum: three different underlying links/events and three opaque
  link-only UNCERTAIN cases survive the information guard. Token count and
  syntactic URL text do not establish event-specific information.
- Other stratum: two later-member lexical assignments group distinct stories or
  generic wording, one canonical-URL assignment groups separate events, and one
  observed-quote assignment inherits grouping of distinct incidents. These are
  descriptive later-member reasons, not complete historical merge attribution.
- Eleven sampled within pairs include causal quote context: ten SAME, one
  DIFFERENT. This is diagnostic context usefulness, not a causal effect estimate.

Cross retrieval returns 7 SAME / 52 DIFFERENT / 5 UNCERTAIN from a fixed sample
of 64 in a 73,875-pair retrieval frame. The seven SAME pairs demonstrate sampled
under-merging. Global reference-story fragmentation remains **unmeasured**;
neither `7/64` nor repeated exact hashes across clusters is a global rate.
The original-create singleton-cluster fraction is 36,374 / 37,147 = 97.9191%.
All 37,147 hidden diagnostic clusters are retained; account-count exclusions = 0.

No D-095 labels or scores were supplied to the fresh judge contexts. The
stratified estimator and 90% proposal are unchanged: population-weighted SAME
fractions, with UNCERTAIN and unresolved labels counted as failures. Exact,
URL and other strata are all reported. Cross-cluster retrieval is a fragmentation
diagnostic only; it does not estimate global reference-story fragmentation or
Story Recall. No editorial prevalence labels are generated in D-097.

The richer accepted D-095 East archive is reused only as development input.
Its original manifest/raw bytes remain unchanged. The explicit
`--allow-legacy-source-local-clock` flag uses its already captured receive
nanoseconds with the repaired code and marks it as a legacy-source diagnostic.
Its comparator uses provider time metadata; this historical archive is never
represented as the new canonical cursor acquisition.

## Reference and split feasibility

[S10_REFERENCE_DESIGN_D097.md](S10_REFERENCE_DESIGN_D097.md) compares A/B/C and
recommends one predeclared issuer DID/domain corporate-disclosure beat, reviewing
every original causal card in that social surface. Semantic specific-event
descriptors create hidden story IDs independently of predicted clusters.
The earliest adjudicated local ROUTE snapshot defines route time. Single-account
and no-link issuer material remain eligible. A registry is optional later
cross-check evidence; registry-only events cannot enlarge social recall.

A fixed residual wider-stream card sample diagnoses discovery misses without
claiming an all-stream unique-story denominator. Waste samples the shared causal
decision-unit frame before contestant outputs, then joins escalation multiplicity
with known unit inclusion probabilities.

The label-free ten-domain D-095 probe found 28 matching exact-deduplicated cards
out of 38,680 English original cards (39,024 raw arrivals): 27 amazon-domain
cards and one apple-domain card. The linear scenario is 1,152 cards/day, above
the illustrative 400-card complete-review cap. DIDs/no-link/short-link coverage
and positive unique-story count are unknown. No narrowed cohort is chosen from
labels or contestant outcomes.

For illustration, 400 complete-scope + 240 residual + 240 waste units require
14.7–29.3 two-pass judge-hours at 30–60 seconds/pass, plus 2.9 hours if 20% need
a 60-second adjudication. These are planning assumptions, not measured judging
performance. Minimum 30 ROUTE stories is not established. A prespecified locked
run with insufficient stories is inconclusive; it must not be extended after
outcomes.

New canonical primary archive payload is 26,204,726 bytes / 210.053 seconds.
Linear payload scenarios: 2.69 GB / 6h, 10.78 GB / 24h, 24.25 GB / 54h, excluding
replay outputs, indices and reference artifacts. Final v5 replay full wall is
31.90 / 33.50 seconds, CPU 30.67 / 32.19 seconds, peak working set about
313.6 / 313.8 MB. These are observed short-run resources; in-memory state grows
with capture volume and no full-duration RAM bound is proved.

The repaired original D-095 replay contains 38,680 original-create cards,
37,147 clusters, 36,374 singleton clusters (97.9191%), 6,080 accepted native
reposts, 8 updates and 578 deletes. Loop/assignment times are 509.32 and
606.94 seconds; process performance varies while output bytes remain identical.
The first process's last successful OS observation records 588.625 CPU seconds
and 2,043,473,920 bytes lifetime peak working set; the last-sample receipt is
explicitly an observed bound, not an exact exit counter. The original-create
pair audit does not measure update-card quality or full reference story recall.
The unchanged historical two-account diagnostic would still project
2,614–5,228 two-pass judge-hours/day. It is not the new reference frame.
The observed state/RAM and naive loop extrapolation remain unsuitable as a
full 54-hour capacity guarantee. The second replay's exact process CPU is
693.296875 seconds; its last successful memory observation is
2,158,403,584 bytes (observed lower bound when final query is unavailable).
Both final repaired-original replays have identical assignments, documents,
blind packets and hidden maps. Their input is the unchanged legacy D-095 archive.

The 6h + 24h + 24h proposal stays unfrozen. Neither all-active-unit judging nor
naive storage/RAM/replay extrapolation establishes a feasible locked protocol.

## Verification and retained attempts

Root verification: **62/62 social-radar tests PASS**, CPython 3.14.4, with exact
source snapshots and full stdout/stderr external. Independent cross-author
read-only review resolved SR-01–SR-04; quote transport and both comparator
contracts were verified. This is internal review, not Rex/GPT approval.

Pre-created output destinations were refused. Earlier pairs with both subscriptions
reconnecting at 60 seconds are mechanics-only and excluded from continuity
acceptance. Earlier replays predate final clock/operation/context fixes and are
superseded, unjudged. Their logs, partial outputs and pins are preserved, not
deleted or substituted for final evidence. The first 3.11 wrapper replay is not
claimed as the final 3.14 run. A postflight hash observation is not represented
as a pre-launch source pin.

All social frames, text, IDs, blind packets, maps, labels and logs remain outside
Git. Committed receipts contain aggregates and hash/path provenance only.
The checkpoint enumerates final evidence, source and deliverable pins, plus
excluded/superseded attempts.

## Exact next action

Fresh Rex/GPT mandatory startup and independent D-097 review of this checkpoint,
source/config/evidence pins, deterministic replays, conservative blinded score,
reference validity and resource assumptions. Keep S10 UNFROZEN.
After review, declare a separate bounded reference-volume/cohort feasibility
block and any remaining source/clustering repair. No Code/Fly, locked capture,
split freeze or S20 until all exit conditions and independent approval are explicit.
