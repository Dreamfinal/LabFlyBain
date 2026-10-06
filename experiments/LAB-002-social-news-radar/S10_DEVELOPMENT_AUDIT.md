# LAB-002 S10 development audit — D-095 candidate method

Status: development only / not frozen. No contestant receives editorial labels.

This is the historical D-095 audit method. D-097 uses a separate development
sample after guarded anchors, an explicit local receive clock and causal quote
context. Its precision definition and 0.90 proposal remain unchanged; D-095
labels/scores are preserved. See [D-097 report](S10_REPAIR_PROBE_D097.md) and
[bounded reference redesign](S10_REFERENCE_DESIGN_D097.md).

## Capture and evidence boundary

One 35-minute prospective capture, posts and reposts, legacy Jetstream
`/subscribe` with `time_us`, deliberately preserves the D-094 surface.
Scheduled same-host reconnects exercise a 3-second cursor overlap.
A second simultaneous subscription to the same source runs without scheduled
reconnects. Compare unique canonical commits in their common provider-time
interval, excluding 3 seconds at each edge. This measures differential observed
loss only; both subscriptions may share an upstream omission.
The current provider docs distinguish legacy v1 from new v2 sequence/envelope
formats. A move to v2 would require an explicit development contract decision.
References: https://github.com/bluesky-social/jetstream-legacy and
https://bsky.network/docs/jetstream/ (checked 2026-10-06).

Connected wall fraction includes initial handshake, failures and reconnect
downtime in the denominator. It does not prove upstream completeness.
Time-based cursors and filtered sequences cannot establish loss-free delivery.
Report overlap duplicates, catch-up and anomalies separately. Unresolved
provider loss stays UNKNOWN, never silently converted to coverage_ok=1.

Raw frames, normalized social records, assignments, blind packets, mappings and
individual labels stay in the external evidence directory. Only code/schema,
aggregate measurements, hashes and this design are committed.

## Blinded same-topic pairs

Build the complete within-cluster original-original pair universe. Native
reposts are checked mechanically and are not copied into semantic pair counts.
Stratify pairs as identical normalized text, common canonical URL, and other.
Take at most 32 pairs per stratum by SHA256 rank with fixed seed d095-v1.
The root retains population counts and hidden mapping. Judges receive opaque
pair IDs plus texts/URLs at the later observation time; they do not see cluster
IDs, merge reasons, strata, thresholds or contestant output.

Rubric: SAME requires the same specific topic/event/claim, including quotations
or commentary on that event. Broad shared subject, ticker or hashtag alone is
DIFFERENT. UNCERTAIN means insufficient context. This measures topic grouping;
it does not certify factual truth or newsroom usefulness.

Two independent passes label SAME/DIFFERENT/UNCERTAIN. Disagreement must be
adjudicated explicitly, with reasons, or remain unresolved. Weighted precision
uses population pair counts, not an unweighted average of strata. Report strata
and sample sizes; missing/UNCERTAIN count as failures in the conservative point
estimate. Per-stratum Wilson intervals are descriptive; no pooled binomial CI
is asserted. The >=0.90 proposal is unchanged. Sparse strata cannot justify
freezing a threshold.

## Fragmentation

Separately sample cross-cluster likely matches through bounded shared
informative text tokens, including retained tags. This does not independently
index facet/embed URLs. Opaque pair packets use the same rubric. SAME pairs
reveal fragmentation cases in that retrieval scope. A later independently
enumerated reference story set must supply story IDs and distinct predicted
cluster counts; this checkpoint does not manufacture that denominator.

This is a retrieval-limited development diagnostic. It cannot establish the
<=0.20 global reference-story fragmentation proposal because paraphrases outside
cheap retrieval and unsampled singletons may contain missed stories. A full
blind reference scope, independently constructed across clusters, is still
required before a population-level gate PASS. Do not estimate global recall
from within-cluster precision.

## Two-account eligibility and editorial sample

Compute rolling distinct accounts within 30 minutes causally; reposts from a
second account count only when the original target was already observed.
Deletes/updates do not retroactively erase previous observations.

Select first-observed clusters from the first 5 minutes of the 35-minute capture,
using local monotonic receive time and the actual acquisition start/end bounds:
only these have 30 minutes of follow-up. Later clusters are right-censored and
cannot be called persistent single-source clusters. Capture-start absence of
prior history remains left-censoring; this sample is not a warmed-up 24h block.

Draw bounded samples of fully-followed single-account and multi-account clusters
using fixed hash ranking. Also inspect a separate, explicitly enriched financial
keyword sample among singletons. Judges see causal content and times, without
eligibility/account-count/cluster-reason flags, and assign:
ROUTE (specific trader-relevant event/claim merits investigation),
WATCH (potentially relevant but insufficient), IGNORE (chatter/promotion/non-event),
UNCERTAIN (context insufficient).

The first snapshot uses the earliest received event index, even if provider
timestamps later regress. Later received content cannot enter that snapshot.
Financial enrichment screens any captured original in a mature cluster, including
later originals; it is offline audit selection, not a causal reference universe
or input to normalization, clustering, eligibility, or a contestant.

Claims need not be verified true to merit investigation. Record whether this is
a reported original claim, a cited report or commentary; do not call a sampled
ROUTE claim a verified single-source scoop. Full follow-up addresses the account
rule only within the local captured surface. A financial singleton ROUTE is
evidence of potential eligibility loss and must not be hidden by the denominator.

## Sizing

Project raw bytes, original/cluster activity, eligible cluster and 5-minute
decision-unit volume to 6h warm-up / 24h development / 24h locked from observed
rates, clearly as single-window scenarios. Bound judge workload with explicit
seconds per snapshot and two passes plus adjudication.
Reference ROUTE story count cannot be inferred from traffic alone. Independent reference enumeration must deduplicate
story IDs and report enrichment/censoring; editorial cluster labels alone are
not unique ROUTE stories. Do not assert that
24h yields >=30 ROUTE stories until representative reference evidence supports
that lower bound. Choose/freeze duration before any locked outcomes.

No LLM/embedding is used for acquisition, folding, clustering or candidate
selection. Semantic work here is bounded offline audit only, never every post.
