# D-097 — bounded hidden reference design for LAB-002 S10

Date: 2026-10-07, Asia/Bangkok. Development design only. **LAB-002 remains
S10 / LAB_READY / UNFROZEN.** This document does not freeze Protocol V1, the
6h + 24h + 24h split, a contestant, or a consequential product decision.

## Recommendation

Use option **A: one predeclared issuer/beat surface with complete all-member
reference review**, with a fixed wider-stream residual sample retained only as
a discovery-miss diagnostic.

The reference surface is a single public corporate-disclosure beat on the
chosen Jetstream source: a finite issuer cohort and its predeclared issuer
domains. The social arm is the primary reference frame; no registry is selected
or acquired for this development block. A future free filing/release registry
may be used only as a post-label cross-check after the social denominator is
observed, and can never add a registry-only story. The cohort, domains, time
windows, account metadata, hash seed, strata and sample sizes are fixed before
locked outcomes. The exact cohort size is chosen after a metadata-only volume
probe; labels and contestant output cannot affect that choice.

Option A keeps single-account and no-link material in the bounded reference
universe, makes enumeration a deterministic metadata operation before any LLM
review, and gives a complete primary denominator for that declared scope. The
wider-stream residual sample is useful for measuring discovery gaps, but it
cannot add weighted stories to the primary denominator. This is a development
recommendation, not approval to enter S20.

## Why A/B/C are compared

| Option | Reference construction | Advantage | Failure / validity limit |
|---|---|---|---|
| A. Bounded beat all-member review (recommended) | Predeclare a finite issuer/beat surface `U` by author DID/domain metadata and review every U original causal card | Complete primary reference for the declared bounded scope; singles are retained | Workload depends on measured U volume; it is not a claim about all Jetstream posts. |
| B. Metadata candidate-only | Review every item found by a predeclared issuer/domain/registry screen | Simple and cheap; all selected members can be reviewed | It has no estimate of stories hidden outside the screen. Recall is only candidate-screen recall and cannot be called complete. |
| C. Candidate screen + residual probability audit | Review metadata candidates plus fixed-hash residual samples | Lower expected review cost and a discovery-miss diagnostic | It is incomplete for U unless every U card is reviewed; residual card weights cannot estimate unique-story inclusion without story inclusion probabilities. |

## 1. Business universe and causal boundary

Let the declared surface be `U_beat`, fixed before the locked capture. The
development recommendation is a maximum 40-issuer scope; the actual roster is
unknown until the label-free volume probe and is selected by the deterministic
public-list policy below.

- at most 40 issuers `I`, selected as the first 40 entries after sorting a
  predeclared public issuer list by SHA256(`d097-issuer-v1` + canonical issuer
  identifier); the actual cohort and manifest are pinned before labels;
- the issuer DIDs/accounts and canonical issuer domains in `I`;
- English original posts first observed on the canonical cursor-bearing
  Jetstream path during the declared scoring interval;
- native reposts, quote targets and already-observed target snapshots attached
  mechanically when available;
- no registry is part of the primary social frame in this development block;
  any later free official filing/release source is optional cross-check evidence
  only and cannot add a story to the social denominator.

The issuer DID/domain manifest is configurable during development but must be
frozen before labels and contestant runs. A social original is in `U_beat` when
its author DID is in `I` or its external hostname is in that manifest. The
social arm enumerates **every** such original causal card. It does not screen
by predicted cluster, account count, URL strength, registry match or
contestant output. The wider Jetstream capture is used only for the fixed
residual discovery diagnostic. This makes the business claim explicit: the
primary experiment is about this finite issuer/disclosure surface, not every
social post.

No two-account minimum is imposed on `U_beat`. Account count is recorded as
metadata and as a residual-audit stratum. A single-account, single-post or
no-link item can be a reference ROUTE case. A native repost remains in causal
attention counts; its URI/CID alone cannot supply an unobserved target claim.
Only target content already captured locally may provide context. No later
target hydration is permitted.

The warm-up interval supplies source and cluster context. The scoring interval
starts at a fixed local monotonic offset after warm-up. Capture-start cases and
records with missing causal evidence are reported as left-censored or out of
scope; they are not silently removed from the wider acquisition audit.

## 2. Independent positive enumeration

Enumeration is contestant-independent and uses no LLM:

1. The social metadata arm emits every English original create and distinct
   content revision/update in `U_beat` during the declared interval. A new
   revision is a new causal card, never a rewrite of a prior card; deletions
   remain tombstone evidence. The create-only volume probe below does not
   measure this additional revision workload. Author DID and hostname membership are deterministic
   metadata operations; no LLM reads the wider stream to discover candidates.
2. Re-delivery folding removes only an exact repeated stream operation, using
   the immutable operation identity `(DID, collection, rkey, operation,
   rev, CID, time_us)` and the capture receipt. Distinct original claims remain
   distinct even when they share a URL, native target, issuer, time bucket or
   predicted cluster. There is no semantic URL/native-target/time collapse in
   the reference frame.
3. Every U card is retained for blind review. The maximum 40-issuer roster and
   a development review cap of 400 cards are planning constraints measured
   before locked outcomes. If the measured U volume exceeds the cap, the
   predeclared roster rule must declare the surface infeasible or choose a
   smaller deterministic roster before labels; it may not downsample after
   seeing labels or contestant output.

The social frame is the complete U review for the declared surface. A future
registry may cross-check issuer/event identity when a matching social ROUTE
snapshot exists, but it cannot add a registry-only story to social recall.
Wide-stream misses are handled only by the residual diagnostic below.

A metadata-only D095 probe may estimate candidate volume. It may parse the
external raw records and registry metadata but must not use the saved labels,
predicted clusters, contestant output or paid services. The raw evidence,
probe script, manifest, output and hashes remain in the external D097 evidence
directory; only this design is committed.

## 3. Story identity independent of predicted clusters

A hidden `reference_story_id` is a semantic event identity assigned by the
reference process, never copied from a predicted cluster. Judges receive opaque
snapshot/card IDs and causal content. They do not receive cluster IDs, merge
reasons, thresholds, account-eligibility decisions, contestant routes or
screen-membership reasons.

After labels are settled, a separate blind identity adjudication creates a
canonical event descriptor containing, when available: issuer, concrete action
or claim, instrument/product, event type, named counterparty, relevant date or
number, and the earliest causal observation bucket. The ID is a deterministic
hash of that descriptor under a versioned namespace. When issuer or registry
metadata is absent, the descriptor uses the specific claim subject and
causal evidence available to the judges. Two cards with the same semantic
event receive one ID even when they were assigned to different predicted
clusters; broad shared subject, ticker, hashtag or domain never forces a merge.

The process records `reference_story_id`, all member card IDs, whether the
story is observed in one account or several, and any optional registry match.
Registry-only records are retained as cross-check evidence and are never
promoted into the social denominator without an observed social ROUTE card.
Story identity is a reference artifact and cannot be used to tune clustering
during this probe.

## 4. Causal `reference_route_time`

Every social record stores `received_monotonic_ns` from the collector's
local monotonic clock, plus provider cursor and provider `time_us` as
metadata. The local clock is the causal ordering clock for this experiment.
Provider time is never the sole basis for a reference route.

For story `s`:

`reference_route_time(s) = min(received_monotonic_ns(card))`

over cards that the final adjudication labels ROUTE for `s` and that fall
inside the scoring interval. The first received causal snapshot wins even if a
later provider timestamp is larger or smaller. A later registry publication,
fact check, quote target or outcome can explain a label but cannot move this
time backward. If no in-scope card is ROUTE, the story has no route time.
Metrics use monotonic offsets; wall-clock conversion is display-only and
requires the pinned capture start mapping.

Already-observed quote-target snapshots may be shown as context. Hydrating a
target after the fact, or using future content to improve an earlier card, is
forbidden.

## 5. Tight editorial rubric

The unit is a specific new claim or event, not generic commentary.

- **ROUTE:** the causal card states or shows a new, specific, falsifiable
  issuer/market event or claim that merits an investigation now. It must
  identify a concrete action, decision, filing fact, result, named actor,
  counterparty, number, date, operational change or similarly testable detail.
  A single account and a single post qualify. A quote or link can qualify even
  when the card adds no extra commentary if the linked/quoted underlying event
  was previously unobserved and the card supplies enough specific evidence;
  later hydration is forbidden. A repeat of an already observed event is not a
  new ROUTE story unless it carries a material new detail.
- **WATCH:** the card is plausibly relevant to the beat but lacks enough
  specificity, evidence or actionability for an investigation call now.
- **IGNORE:** generic sentiment, price chatter, promotion, broad ticker/hashtag
  discussion, opinion, prediction, recap, duplicate, commentary with no new
  material fact, or a link whose card adds no specific claim/event.
- **UNCERTAIN:** the causal evidence is too incomplete or conflicting to choose
  reliably. UNCERTAIN is retained and reported; it is never silently treated as
  ROUTE or IGNORE.

“New” means new in the observed causal evidence, not merely newly seen by a
different account. A post that repeats an already observed event is not a new
ROUTE story. A later post can be ROUTE for a genuinely new material detail of
the same `reference_story_id`. Labels mean investigation-worthiness, not
truth, and do not certify a scoop.

## 6. Blind two-pass adjudication

Pass A and pass B independently review the same fixed cards using fresh
contexts and the rubric above. Each pass records label, concise reason,
specific-event descriptor, and any proposed story grouping. Neither pass sees
contestant output or predicted-cluster information. The packet includes only
causally available text, URLs, provider metadata permitted by the packet
schema, and already-observed quote-target context.

A fresh adjudication context sees only the two label packets and causal
evidence, not contestant output. It resolves label and identity disagreements
with a reason. If the evidence cannot support a reliable resolution, the final
label is UNCERTAIN. The disagreement rate, adjudication rate, and unresolved
count are reported. The primary analysis never recodes UNCERTAIN as a success.

The same-model, two-pass result is an internal development audit. It is not
human or inter-model freeze validation and cannot by itself authorize S20.

## 7. Residual discovery and negative/waste samples

The primary U frame is complete because every U original causal card is
reviewed. A separate wider-stream residual diagnostic is still useful for
detecting claims outside the declared issuer/domain surface. Before labels and
contestant outcomes exist, hash-rank the wider capture into fixed strata such
as author in/out of the issuer cohort, issuer-domain link present/absent,
native quote/repost target present/absent, first-observed time bucket, and
single-account versus multi-account metadata at the declared follow-up point.

Draw a fixed sample, for example 30 cards per declared stratum up to a maximum
of 240 cards per scoring interval. The seed, hash function, stratum definitions,
target counts and replacement rule are frozen before outcomes. The sample
includes single-source/no-link cases. It diagnoses discovery misses and card
prevalence outside U; it does not enter the primary unique-story denominator.

Do not use Horvitz–Thompson card weights to estimate unique stories. A story can
have an unknown number of cards and therefore an unknown story inclusion
probability. A residual ROUTE card is reported as a discovery-miss case with
its card sampling probability and miss taxonomy, but it is not converted into
an estimated unique-story count and does not expand the primary denominator.
A zero residual positive is evidence about the sampled residual only; it does
not prove all-stream completeness.

For waste, define the frame `D` as **all shared causal decision units** exposed
to Route-All and the contestants during the declared scoring interval. Build
this frame before contestant execution and hash-rank a fixed uniform or
prespecified stratified sample, for example up to 240 units. Each sampled unit
receives the same blind two-pass ROUTE/WATCH/IGNORE/UNCERTAIN reference label
from its causal snapshot. After contestants run, join escalation counts to the
sampled units and use their known unit inclusion probabilities for waste
estimation. The sample is selected without contestant routes, scores,
thresholds or reference labels; it is not a post-only sample.

## 8. Recall claims and validity boundaries

Report three distinct quantities:

- **Conditional scoped recall:** recall of adjudicated `reference_story_id`
  values formed from the complete all-member U review, using the causal
  route-time window. It is conditional on source capture, the frozen issuer/
  domain scope, causal deduplication and the U review boundary. A registry
  event with no observed social ROUTE snapshot is outside this social recall
  denominator and is reported as an unobserved registry cross-check.
- **Candidate-screen recall:** if a candidate-only implementation is measured,
  recall against its metadata candidates is a diagnostic only and cannot be
  claimed complete because U or wider-stream stories can be missing.
- **All-stream recall:** not estimated or claimed. This design does not cover
  every Jetstream post, every issuer, every platform or unobserved upstream
  loss.

If residual positives are observed, the primary result keeps the complete U
denominator and reports those cards as wider-stream discovery misses with
their card-level sampling evidence. It does not add a weighted residual story
estimate because unique-story inclusion probabilities are unknown. If residual
sampling finds no positives, report the observed U stories and the
prespecified card-level diagnostic bound; no all-stream zero-miss claim is made
from a finite sample.

Story Recall 30m remains:
`stories with any matching contestant escalation by reference_route_time + 30m`
divided by the declared reference-story denominator. The denominator,
discovery status, residual card diagnostic and unresolved UNCERTAIN count are
shown beside the metric. Route-All and radar workload are computed on the same
causal decision frame.

## 9. Development sizing and fixed split rule

Use D095 external raw evidence for a deterministic metadata volume probe only.
D095 observed 38,680 originals in 2,100 seconds and projected approximately
1.59 million English originals and 114,542 ever-eligible clusters per 24-hour
linear scenario. The probe must measure the fraction matching the proposed
issuer/domain surface and the resulting candidate-card count; these are not
assumed in advance.

### Label-free illustrative domain probe

Before counting, a candidate-only manifest was declared as ten canonical
domains: `apple.com`, `microsoft.com`, `alphabet.com`, `amazon.com`,
`nvidia.com`, `tesla.com`, `meta.com`, `netflix.com`, `intel.com` and `amd.com`.
This is a development probe, not an issuer roster: DIDs were unknown, domains
were not changed after the count, and no claim is made that the domains define
issuer authors or no-link coverage.

The metadata-only scan of the external D095 primary `frames.ndjson` covered
2,100 seconds and 39,024 raw English original post-create arrivals. Exact
operation/redelivery deduplication using `(DID, collection, rkey, operation,
rev, CID, time_us)` leaves 38,680 unique original cards, matching the D095
accepted-original count. The fixed URL-domain screen found 28 raw matching
arrivals and the same 28 exact-deduplicated cards: 27 for `amazon.com` from four
authors and one for `apple.com` from one author; the other eight domains had
zero matches. The linear 24-hour deduplicated-card projection is about 1,152
cards, already above the illustrative 400-card all-member review target. This
candidate manifest is therefore a volume warning and may be declared infeasible
for a locked design; it is not a positive-story estimate and must not be
narrowed after seeing this result. No-link and shortened-link issuer cards are
omitted, so the probe cannot support a recall or prevalence claim.

Original probe script: external `d097-domain-probe-20261007.py`, SHA256
`8D3598D7FA203866C13B14DB985D94181E7DB62BBDAA8F0C138AE7E426999EB1`.
Original output: external `d097-domain-probe-20261007.json`, SHA256
`00D67D36844FE906245364693137210571B22959CBBBD0AEC7D0DF4D4524489E`.
Revised exact-dedup script: external
`stage/lab002-d097-development/d097-domain-probe-dedup-20261007.py`, SHA256
`1A9917A6EA50CAE7BD64F52AB63AB8D7489F35B6FE90EF9030E516ACB80A5F14`.
Revised output: external
`stage/lab002-d097-development/d097-domain-probe-dedup-20261007.json`, SHA256
`474454E80B07B38DCE51EDDBF59420858C2E41959446CCA6992722CF5A18B2F8`.
Both probes read raw D095 frames only; neither reads labels, cluster outputs,
contestant routes or paid services.

Let `U` be every original causal card in the bounded issuer/domain surface,
`R` the fixed wider-stream residual diagnostic sample and `W` the fixed sample
of shared causal decision units. A practical development target is `|U| <= 400`,
`|R| <= 240`, `|W| <= 240`, with the maximum 40-issuer roster and manifest
chosen before locked outcomes. If the pre-lock metadata probe exceeds the
declared all-member review cap, use the predeclared deterministic roster rule
or declare the surface infeasible; never downsample after seeing labels or
contestant output.

The expected positive unique-story count is **unknown until measured**.
Choose the warm-up, development and locked durations and sample sizes before
the locked outcomes are opened. Do not freeze 6h + 24h + 24h from this
document. If the locked reference has fewer than 30 unique adjudicated ROUTE
stories after the prespecified discovery accounting, report the result as
**inconclusive** and do not extend the locked run, add stories, or retune the
split. A later run would be a separately declared protocol.

For illustration only, if `|U|=400`, `|R|=240` and `|W|=240`, 880
review units receive two passes. At 30 seconds per pass this is 14.7
judge-hours; at 60 seconds it is 29.3 judge-hours. If 20% require a 60-second
adjudication, add about 2.9 hours. These are planning scenarios, not measured
performance and not a daily forecast. The U card count, residual card
inclusion probabilities, decision-unit inclusion probabilities, adjudication
rate and unique-story count must be measured and reported.

## 10. Evidence, storage and replay limits

Raw frames, registry records, snapshots, candidate maps, sample frames,
individual labels, identity map and adjudication packets remain outside Git.
Pin the analytic/script source, external evidence manifest and every output
hash. Do not store raw social content or labels in the repository.

D095 stored approximately 218,131,125 archived primary payload bytes for a
35-minute run; its linear scenarios were 2.24 GB for 6h, 8.97 GB for 24h and
20.19 GB for 54h. The first replay observed at least 2.04 GB process working
set on a 16.44 GB host. Fold/cluster elapsed times were about 332–392 seconds
for the bounded replay, and naive 54h scaling was about 8.5–10.1 hours. Those
figures exclude the new registry, candidate index, packet generation,
adjudication and health checks. They are planning evidence only, not a
long-duration guarantee.

Upstream completeness remains UNKNOWN even with good connected-time coverage.
The canonical Jetstream cursor, local monotonic receive clock, reconnect
behavior, registry capture continuity and left/right censoring must be pinned
before any freeze review. A bounded reference can be internally reproducible
while still missing stories upstream or outside `U_beat`.

## Development decision

Proceed with **option A** as the next S10 design/probe: one predeclared
issuer/disclosure beat, deterministic DID/domain enumeration of every U
original causal card, exact operation/re-delivery deduplication only, optional
registry cross-check, fixed wider-stream residual diagnostic and fixed shared
decision-unit waste sample, plus blind two-pass adjudication with explicit
UNCERTAIN handling. Use the D095 raw evidence only for the label-free probe
described above. Keep LAB-002 S10 / UNFROZEN; do not alter current state, freeze
the split, tune Code/Fly, or make a consequential product choice from this
design.
