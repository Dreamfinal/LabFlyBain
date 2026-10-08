# D-110 — Stage-1 Attention Selection Protocol proposal

Date: 2026-10-09, Asia/Bangkok. Base: `b1b89c6793244ca9e1968572f8a238ec4610941a`.
Status: **PROPOSED / UNFROZEN / S10 ONLY**. This document authorizes no execution.
Machine-readable counterpart: [plan](stage1-attention-plan-d110.json).

## 1. Question, boundary and estimand

Can a cheap attention policy preserve trader-relevant stories while reducing
downstream investigation on a noisy newsroom watchlist? Compare strong bounded
Code and Fly on the same prospective, locally observed Bluesky author-feed tape.
Browser/HTTP automation performs mechanics; Code/Fly selects attention;
the LLM operates only after ROUTE. News Value is hidden evaluation truth.

The primary estimand is **15-minute Story Recall versus gross downstream calls
and serialized input tokens, conditional on the predeclared mixed watchlist and
its observed causal prefixes**. It is not recall of all Bluesky, all news, or
the company's 2,000 articles/day target. No observed absence proves no event.
Stage 1 evaluates SKIP/ROUTE only, with no active-navigation claim.

D109 accepts D108 as one recorded-path HTTP mechanics proof. D108's Reuters
capture is permanently mechanics/development-only, excluded from all Stage-1
quality denominators. Neither its OPEN nor its root-only EXPAND proves any
alternate outcome. A5 remains S99 immutable. D107 strategy and D103 no-oracle
rules remain binding. This proposal specializes the older D107 draft for Stage 1;
it does not freeze, rewrite or approve that draft.

## 2. Business-valid mixed frame, selected before content

Propose **MIXED-BSKY-AUTHOR24**: one platform/host/method, 24 fixed author feeds.
It models a newsroom desk's finite watchlist rather than a publisher syndication
test. Include every observed in-scope feed slot, irrespective of topic, engagement,
links, repost status or apparent newsworthiness. No keyword/news filter selects
posts. English is the proposed editorial remit; non-English and unavailable text
stay in traffic/cost denominators and receive out-of-remit/UNCERTAIN annotations
as applicable, not a silent prefilter.

| Lane | Authors | Identity-based inclusion before labels | Why it belongs |
|---|---:|---|---|
| N: news publishers | 6 | News organizations in a dated newsroom source directory; include domain-bound Reuters as one slot | Broad finance, macro, technology and regional reporting |
| R: reporters / analysts | 6 | Public professional affiliations in that directory, verified independently of feed posts | Original reporting, specialist discussion, rumors needing investigation |
| O: official / institutional | 6 | Issuer/regulator/central-bank/exchange directory entries with organization-owned identity evidence | Quieter disclosures and primary statements, including single sources |
| C: community / general social | 6 | Dated public community-directory entries nominated for general discussion, not selected as known noise or useful stories | Ordinary discussion, promotions, repetition and potential unexpected news |

Roster procedure is a **blocking pre-acquisition declaration**, not a completed
roster: owner/editor supplies one dated finite directory per lane with URLs,
membership criteria and provenance; a resolver checks only identity metadata,
domain/profile roundtrip and public endpoint eligibility. Retain all candidates
and exclusion reasons, including unavailable ones. Deduplicate DIDs across lanes
using priority O, N, R, C, then select the six smallest SHA-256 values of
`D110-roster-v1|lane|DID` among qualified entries per lane. Freeze the full pool,
selected DID/handle roster and bytes before any author-feed request. Reuters is
a declared reserved N slot; hash-select the remaining five N authors. No follower,
engagement, activity or story-quality threshold selects authors. Directory bias
is disclosed; this is not a random sample of the social network.

Before freezing the pool, editor must attest that N/R/O together cover at least
macro/rates, corporate/earnings, technology and one regional/geopolitical beat,
and that C is general conversation, not another publisher lane. If qualified
identity supply or beat coverage is insufficient, return a failed frame gate to
owner. Do not try alternative seeds or replace members after reading posts.
No official source is asserted to exist on Bluesky merely to fill a slot.

Third-party links to issuer domains stay discovery traffic. They do not become
issuer-owned O references. Singles need no second author or corroborating link.
Noise/important-story supply is an expectation from the mixture, **not measured**;
after authorized reference work, inadequate diversity/supply is a readiness
failure or UNDERPOWERED, never an invitation to choose a nicer interval.

The same author-feed method can serve each DID, but D108's exact Reuters allowlist
and one-actor process are not a roster implementation. Roster support, feed-slot
provenance and scheduler mechanics require a separate authorized revalidation.
No multi-platform adapter, search, custom-feed ranking or firehose is added here.

## 3. Fixed capture schedule and observation universe

Proposed schedule: each author is polled once per five-minute round, in fixed
lane/DID order, at 24 slots spaced 12.5 seconds. One request per slot:
`getAuthorFeed(actor=DID,limit=10,filter=posts_with_replies,includePins=false)`
on `https://public.api.bsky.app`. Request the head, no pagination or adaptive
backfill. Select the first ten native feed slots; preserve native response order.
No action can change polling, batch size, member, cursor or subsequent exposure.

Ceilings: 6,912 scheduled requests and 69,120 slot presentations per 24h;
one response <=1 MiB, <=7 GiB raw response bytes per 24h; no concurrent requests,
timeout 10s, zero retries within a slot. A response that crosses its next slot
is cancelled and logged; do not accelerate later polls to catch up. 401/403/429,
terms/access changes or repeated transport failures halt acquisition and require
review; do not rotate identity/IP, bypass controls or substitute a source.
Other failed slots remain gaps, with no retry or replacement window. Empty
responses are successful empty snapshots and contribute to supply diagnostics.

These are proposed local caps, not a provider quota. Metadata preflight and
documentation requests have separate declared counters and do not consume a
contestant's attention. Dataset capture cost is shared once, allocated equally
for accounting; independent live capture by each policy is forbidden.

Full response receipt creates local availability; source createdAt/indexedAt
never backdate it. Tape rows retain request/receipt UTC and monotonic times,
response hash, lane/actor, native rank, URI/CID, slot/repost provenance when
present, truncation/omission counts and errors. A same URI may appear in several
slots/lanes; those are repeated exposures, not independent stories.

Primary eligible attention row is one feed-slot presentation from a successful
receipt, expanded in native rank order after the response is fully available.
Each row contains its bounded current evidence and immutable identity. Missing
or deleted bodies get a mask; never hydrate a parent, quote, article, image or
future revision. Receipt-order/slot-rank tie-breaking is fixed. Failed requests
emit GAP rows with no selectable item. Global first-observed clocks persist
across lanes; first-observed is not reset to a source's publication time.

All rows, receipts, versions and gaps are retained externally with append-only
sequence/hash chains and detached seals. No raw social text or judge packets
enter Git. Purges/deletions require receipts and invalidate affected replay
claims. Local fsync/hash seals are not a WORM or crash-survival attestation.

## 4. Identical causal exposure and replayable actions

Both contestants receive byte-identical row evidence at the same tape-relative
logical timestamp and order. They start with identical empty state, receive the
same warmup, and cannot read future rows, raw responses, labels, reference IDs,
other contestant outputs, network or route-editor feedback. Accelerated replay
uses captured inter-arrival deltas; process scheduling cannot alter source time.
Pair input hashes and prefix clocks must be proven at S60 before execution.
Dispatch time is `max(row_receipt_time, previous_decision_finish)+measured
decision_wall`; per-policy backlog is counted, never used to change source
exposure or drop rows. Include payload/queue work in the resource ledger and
route delivery clock. Identical exposure times do not imply identical output
latency; timed credited recall includes each policy's actual queued delay.

The shared immutable tape excludes D108 recorded policy actions/navigation
history and its remaining-action counters. Those would carry an earlier policy's
state into the new experiment. Each contestant has its own local counters/state
initialized to the same ceilings; remaining budgets can differ only because its
own actions consumed them, and cannot change future shared observations.

At each eligible row emit exactly one `SKIP(row_id)` or `ROUTE(row_id)`.
The target must be the current presentation, with no batch multi-target route.
SKIP declines this presentation; it is not permanent deletion of an item.
It may be reconsidered only when naturally presented again. ROUTE sends current
bounded evidence into a local downstream queue; it reveals no new evidence and
does not mutate the tape. A LLM/editor can consume that queue after ROUTE, but
its output never feeds either Stage-1 policy. No OPEN/EXPAND/NEXT/BACK, arbitrary
click, retained-item route between rows, or counterfactual navigation is allowed.

Missing action/timeout is recorded as a harness SKIP and a failure, not forgiven.
An invalid target/schema/action or budget violation fails contestant conformance.
No moving to an earlier snapshot using future engagement/text. Repeated ROUTE
attempts still consume quota, even if a common queue gate suppresses an exact
repeat. Only one decision per row is legal.

## 5. Shared cheap input, with no reference oracle

Proposed version `stage1-evidence-d110-v0.1`: NFC text <=4,096 codepoints;
author DID/handle <=256; current URI/CID; source-time strings; receipt delta;
four nonnegative engagement counts or missing masks; <=16 URLs, <=16 hashtags,
<=16 cashtags, <=32 number strings; native parent/root/quote URIs, no hydration.
Each canonical row <=32 KiB. Preserve truncation and missing flags. Counters
use `log1p`, clipped at 16; time gaps clipped at 24h and scaled by 24h.

Normalize text with NFC/casefold and Unicode letter/number token runs. Bound to
256 lexical tokens, first-occurrence order; URLs remain literal parsed host/path,
lowercase host and remove fragment only. No answer-derived lists, semantic URL
merges or topic clusters. Hash namespace-tagged lexical/author/URL/relationship
tokens using SHA-256 into 4,096 nonnegative sparse buckets, max 128 nonzero entries
by first occurrence, binary within row. Same collision rules, missing masks,
metadata scalar vector and row IDs go to both. Pin exact Unicode, parser,
tokenizer/serialization versions and fixtures before S20; D110 proposes the
contract without implementing it. No pretrained embeddings or LLM preprocessing.

Contestants may maintain causal cheap statistics or learn sparse weights from
development reference targets in their later authorized states; no runtime
reference field or precomputed News Value scalar enters the shared encoder.
They may not build a raw-text semantic model, an editorial ontology/keyword
answer bank from labels, or learn on locked feedback. Allowed sparse learning
is regularized statistical estimation on the fixed evidence representation,
audited as part of baseline freeze. Encoder and Fly transduction costs are counted.

No shared semantic clustering is needed for the primary trial. Offline reference
stories are independent of row IDs. This avoids reusing D101's failed merges as
truth. It does not declare the historic .90 precision/.20 fragmentation gates
passed or lowered; a later shared clustering proposal must satisfy those joint
quality gates before use. Do not gain precision simply by fragmenting stories.

## 6. Equal budgets and credible contestants

| Dimension | Proposed identical Code/Fly ceiling |
|---|---:|
| Eligible presentations / decision actions per day | 69,120 / one per presentation |
| ROUTE attempts | `ceil(.35*n_seen)` cumulative per UTC day; <=35% plus at most one rounding credit |
| OPEN / EXPAND / navigation | 0 / 0 / 0 |
| Online numeric state, caches, weights and transduction | 64 MiB total |
| Whole contestant process peak RSS | 256 MiB, common runtime reported separately |
| CPU | single logical core; <=1 CPU-second per 100 rows |
| Decision wall time | p99<=100ms; maximum1s; accumulate compute queue delay |
| Development search | <=64 full candidate evaluations, <=8 CPU-hours each arm |

The ceiling rule gives the first row one route credit, avoiding forced initial
skips at quota resets. Both have the same rule; count exhaustion/denied routes
and analyze early-story losses. Unused
quota carries within a 24h UTC budget day, never across midnight. Warmup rows
do not bank quota for scoring. Five route-fraction operating points are fixed
at .10/.20/.25/.30/.35; primary .35. Thresholds/mappings for each are selected
on dev, frozen and replayed causally. No locked threshold interpolation to hit
95%/98% recall. Report observed curves; report 98% as NOT_REACHED when appropriate.
These caps are proposals to validate, not borrowed A5 or D108 requirements.

Strong Code family must include a regularized sparse linear learner with causal
recency/activity/native-identity statistics and dedup state, plus a bounded
temporal novelty/change-detection comparator. Code may use the same available
evidence and numeric memory as Fly; do not restrict it to EWMA/CUSUM spikes or
remove lexical/source information. Declare candidate grids/seed/selection
objective before development. Use chronological internal dev folds; choose
highest 15min Story Recall subject to primary workload/resource constraints,
then fewer calls, fewer input tokens, lower CPU and lexical config-ID tie-break.
If no Code variant qualifies, report baseline readiness failure; no Fly win.

Fly must name an actual connectome-derived circuit or explicitly identified
Fly-inspired mechanism, provenance, fixed input transduction and parameter grid
before S20. This is unresolved, not permission to recycle A5 parameters. Do not
hide a stronger semantic controller ahead of Fly. Both receive equal search
evaluation/time limits and the same released dev information. Biological mapping
cost and configuration attempts count. Code freezes at S40; Fly cannot cause a
Code retune after seeing its locked outcomes. Hybrid is deferred; missing-story
complementarity is descriptive only, with no post-hoc rescue contestant.

## 7. Independent hidden reference and earliest causal ROUTE

Use two independent qualified human investment-news editors plus a third blind
adjudicator. They review the complete eligible bounded evidence ledger, including
singles and every retained version, regardless of contestant routes. No sampling
only routed items, minimum-account rule, popularity gate or contestant clustering.
Identical exact body versions can be reviewed once and projected to their later
presentations only after checking changed engagement/context. Semantic evaluation
is not performed in D110. Human reference review permits a complete denominator
while respecting **LLM only after ROUTE**; no LLM labels/summaries on skipped raw
traffic. Reference review is offline, isolated from runtime and calibration access
to locked data. Use no future market prices or later fact-check outcome.

| Label | Causal meaning at this prefix |
|---|---|
| ROUTE | Visible evidence warrants an expensive investigation now: a concrete potentially material new fact/change/allegation with trader consequences and sufficient attributable evidence to investigate |
| WATCH | Potential relevance, but currently too little new/material evidence; reconsider on a later observed change |
| IGNORE | Out-of-remit, ordinary chatter, promotion, repetition without new material facts, or no plausible investment consequence now |
| UNCERTAIN | Missing/ambiguous evidence or unresolved judge disagreement prevents a defensible classification |

ROUTE is not approval to publish or proof a claim is true. A credible single
source can suffice for investigation; do not require two sources. A rumor can
be WATCH, UNCERTAIN or ROUTE according to current attribution/materiality,
never according to a later price reaction. Known publisher status alone is not
ROUTE. Every decision has a written rationale and non-scalar hidden News Value
tags: MATERIAL_CHANGE, TRADER_CONSEQUENCE, MAGNITUDE, NOVELTY, TIMELINESS,
PROMINENCE_RELEVANCE, EVIDENCE_CREDIBILITY, REPETITION, INSUFFICIENT_EVIDENCE.
Tags and materiality tier remain evaluator-only; no aggregate importance score.

Story identity is editor-created `reference_story_id`, unrelated to contestant
bucket/topic/cluster IDs. Merge only the same event/catalyst/material phase;
same company/topic alone is insufficient. Distinct material updates get linked
child IDs, not repeated credit for the same story. One post/source may define a
story. Map all decisive rows/versions to IDs, including shared rows supporting
more than one story. Keep issuer-owned provenance separate from third-party
links, irrespective of whether either becomes ROUTE.

Review process: randomized opaque packet IDs, no Code/Fly names, scores,
actions, route counts, workload or winner hypotheses. Editors independently
annotate prefix decisions and provisional stories; adjudicator reconciles
identity and decisions blind, retaining originals/confidence/disagreements.
Story consolidation can use the full ledger solely for identity, but determining
`t_route_star` requires a second chronological prefix-only pass: find the first
receipt/row whose visible evidence is enough for ROUTE, without later hydration.
Record decisive row IDs, exact prefix hash, first relevant observed time,
earliest ROUTE UTC/monotonic/ordinal and materiality tier. Judges may not backdate
an earlier vague post using a later confirming update.

A story is eligible only if at least one bounded current-row packet can justify
investigation; a reference cannot demand combined unseen/retained row payloads
that neither policy can dispatch. Earlier prefix context may establish novelty
and story identity, but decisive dispatchable evidence must exist in that row.
A credited route packet must contain decisive evidence for that story at a
time >=t_route_star and <=t_route_star+15min. Later repeats with adequate evidence
can earn first credit; no credit for a vague early packet just because a later
update validates the story. Multiple packets/rows/stories use many-to-many
mapping; each story earns recall once. Unrouted stories remain in the denominator.
Stories needing unseen articles/thread branches remain WATCH/UNCERTAIN for this
bounded-view estimand; report this limitation separately.

Unresolved UNCERTAIN story identities/decisions remain explicit, never IGNORE.
Primary uses adjudicated definite ROUTE stories; additionally compute worst-case
recall with every potentially ROUTE uncertain story added as a missed story.
Require uncertain fraction<=5% of potential ROUTE stories and worst-case recall
to pass the absolute recall gate. If identity ambiguity prevents a finite bound,
reference gate fails. Report inter-editor agreement, disputed-single fractions,
audit completeness and judge-hours; deterministic label replay is not human gold.

## 8. Workload, duplicates and resource accounting

One common downstream contract: each ROUTE attempt constructs a canonical UTF-8
JSON packet from current substantive row fields only, plus a fixed investigation
prompt. Billed substantive packet fields are URI/CID, text/author/source time,
engagement/URLs/hashtags/cashtags/numbers/relations/reposter identity and every
missing/truncation flag that changes what an editor sees. Row/lane/rank, receipt
delta and local receive/first-observed clocks belong only to the non-billed audit
envelope; they are never in the model prompt or cache projection. The cache key
covers every byte of the final billed packet including the fixed prompt and
post-truncation evidence; different billed packets cannot share an exact-cache
entry. Prompt/schema/tokenizer hashes are part of its cache namespace.
No linked-page expansion, future context or reference_story_id is in the packet.
Freeze prompt bytes and tokenizer package/vocabulary hash (`cl100k_base` proposed,
version unresolved), maximum4,096 total input tokens and 512 output tokens before
S20. Truncate evidence deterministically at field/token boundaries, same rule
for Route-All/Code/Fly; record removed fields and tokens. Never selectively
truncate only a contestant's difficult packets.

Report two Route-All denominators on the identical exposure tape: gross one
packet per eligible presentation and common exact-cache net packets. Exact
queue key is `URI|CID|SHA256(final canonical billed packet)`; the projection
includes every billed field, mask and truncation flag defined above. Transport
fields remain only in the audit envelope and never create artificial cache
misses. Gross attempted-token burden is charged even for an identical billed
packet served from cache. A changed body, engagement or reposter creates
new evidence and a new call. Common cache uses
64MiB LRU, same daily reset and no reference story equivalence. Report cache
evictions, hits and repeated attempts. Cache behavior is exercised on each
policy's own routed packet history, not filled from Route-All on its behalf.

Gross Workload Rate = all ROUTE attempts / eligible presentations. Net Call Rate
= actual common-cache misses / Route-All common-cache misses. Gross Input Token
Rate = all attempted serialized packet tokens / Route-All gross tokens; net
rate includes cached-call billing if applicable. Every repetition counts in
gross calls/actions/tokens; also report duplicate packets and repeated calls per
independent reference story. No hidden offline dedup by reference IDs. WATCH/
IGNORE waste and UNCERTAIN escalations are separate; supply/noise proportions
are not inferred from traffic counts alone.

Primary savings require both gross and net calls and input-token reductions;
this prevents apparent savings from merely removing repeated poll windows.
Route-All is an uncapped cost reference, not a budget-matched contestant.
Eligible slots with missing/unavailable bodies still incur the same packet cost.
GAP rows from failed requests have no action and are excluded from every policy
and Route-All presentation/call/token denominator. Failed transport, bytes,
logging and outage time remain in a separate shared resource/coverage ledger.
Neither a gap nor an unseen event is counted as a scored negative story.

Stage-1 main measurement may serialize/count without paid LLM calls. Those are
**projected dispatch/input workload**, not observed total LLM spend. If later
authorized downstream execution occurs, log model/version/prompt, input/output/
reasoning/cached tokens, retries/failures and actual cost for each post-ROUTE
call; no assumed output savings or zero-priced reasoning. An output upper bound
of 512 per net call is reported separately, never sold as realized savings.
Reference judging cost/human time is separate from production runtime savings.

Attention Inspection Rate is one for both policies: every eligible row is
processed and Stage 1 has zero OPENs. Report decision actions per recalled story,
ROUTE attempts per recalled story, quota exhaustion, repeated URI/CID exposure
fraction and downstream duplicate burden separately. Do not describe fewer
routes as less acquired exposure or infer browser-navigation savings here.

Resource ledger includes common capture/executor, extraction/encoder, tape I/O,
guard/logging, policy initialization/weights/transduction, process RSS/CPU,
queue/cache/payload tokenizer, failed attempts and downstream calls. Show both
shared-once and equal-attribution end-to-end cost; no counting Fly core alone.
CPU uses raw process_time_ns with empirical resolution caveat; quantized/unresolved
comparisons are INCONCLUSIVE. Wall uses monotonic high-resolution measurement;
replay wall and recorded news latency are distinct. Five fresh timing repetitions,
paired alternating Code/Fly order and warmup excluded from quality; count quality
once. Include warmup/startup cost separately. No microsecond speed claim from D108.

## 9. Prospective split and sequential scientific lifecycle

Proposed fixed future acquisition: first full Monday 00:00 UTC at least 72h after
owner-approved protocol freeze and acquisition preflight; exact timestamps
signed before first content request. Seven consecutive UTC days dev, then seven
days embargo, then 28 consecutive UTC days locked. Last 24h of embargo is locked
warmup, inaccessible to tuning. Windows do not overlap; prior D094-D108 data are
development history only. All captured acquisition happens in authorized S20;
locked bytes/seals go to a separate custodian boundary before development access.
S30 validates dev reference and label-free locked seals/split/mechanics only.
Do not open locked semantic labels or controller outcomes during S10-S60.
After the S70 frozen outputs are sealed, independent human judges create locked
reference blind to those outputs; only S80 combines reference and policy results.
Locked story/power counts cannot be used for S30 readiness or policy selection.

Warmup uses identical empty-start state and warmup tape; one continuous bounded
state across scored days, quotas reset at UTC midnight. Locked story denominator
contains newly ROUTE-eligible stories with t_route_star in locked time and a full
15-minute opportunity before its fixed end; terminal15min stories are reported
as right-censored, not silently counted as easy successes. Stories already ROUTE
before locked start are carry-in diagnostics/cost, not new-story recall. New
material phases can qualify only under the frozen child-story definition.

Later prefix-only identity matching can detect exact cross-window duplicates
and carry-in; locked identities/labels never leak into dev selection. A continuing
event after embargo is not automatically a novel story. No replacing locked
interval for event density, source health, quiet weekends, bad news mix or scores.
Gaps/deletions stay in the original manifest and affect qualification. No extension
or stopping once a desired story count/p-value is reached.

Before S20 freeze source/roster/schema/encoder/payload, circuit/search families,
budgets, exact timing/splits, human reference process and numeric gates. S20 only
acquisition/harness; S30 validates data/reference/isolation; S40 Code dev freeze;
S50 Fly dev freeze; S60 fair-input and measurement validation; S70 locked run;
S80 fixed analysis; S90 decision. Each exit needs its own evidence and applicable
independent acceptance. D110 does not skip S20 or perform any of these steps.

## 10. Supply, power and qualification before claims

Before S20, label-free metadata mechanics must support all 24 declared authors,
schedule/rate/storage, .99 on-time scheduled-slot success proposal, traffic-volume
and human-review affordability forecasts. An HTTP200 empty response is not story
supply; owner must accept the uncertainty of prelabel power assumptions.
S30 dev reference validates the frozen planning assumptions and adjudication
process; a failure blocks later execution and requires S10/version review.
After S70 sealed outputs and blind locked reference, S80 trial qualification
requires >=300 distinct definite locked ROUTE stories, >=24 populated UTC-day
blocks, >=100 distinct WATCH/IGNORE stories and >=30 ROUTE stories each in
single-source, nonpublisher and quiet slices. Quiet means engagement<=5 at
t_route_star; loud negative means engagement>=100 at its first judged row.
Those numeric slice rules are fixed before labels and cannot select the frame.

All rows/versions must be accounted in the reference (100% inventory audit),
two-editor adjudication complete, and local on-time slot success>=.99. This is
scheduled-view availability, **not provider-global coverage**. Report each lane,
missing/inaccessible content, truncation and burst-overflow risk. If the one-page
head misses inter-poll items, observed-frame recall can still be calculated,
but production-wide recall remains unknown. No source-quality assertion from
the formerly successful Reuters four requests.

300 is an absolute-estimation floor, **not adequate power for a Fly advantage**.
Predeclare one primary comparative claim at route fraction .35: workload improvement
>=10 percentage points vs Code, with recall noninferiority margin1 percentage
point and no resource/latency regression. Planned alpha.025 one-sided, power.80.
For paired recall differences, approximate effective story requirement:
`n_eff >= (1.96+.842)^2*q/(.01^2)`; at discordance q=.02 this is 1,571, rounded up
to 1,600. This q is a planning assumption, not evidence. With design effect2,
plan for>=3,200 observed ROUTE stories; higher dependence/q needs more, not a
weaker margin. For daily workload differences, assume sd=.15 and a true
improvement.20 against the required minimum.10: the detectable gap.10 implies
about 18 independent day blocks; require>=24 and reassess correlation. A true
improvement exactly.10 cannot have 80% power to clear a lower-bound .10 gate.
The formula
and assumptions freeze before S20. S30 dev must supply feasible variance/
discordance/reference-hour estimates before Code development; a failed forecast
blocks execution and requires versioned S10 review, not locked inspection.
Numbers are owner-review proposals, not a
promise that24 Bluesky authors will supply them in28 days.

Primary absolute recall: require the minimum of one-sided95% Wilson and the
dependence-aware block/family-bootstrap lower bounds>=.95; Wilson alone is
descriptive unless independence is established. Apply the same conservative
bound to worst-case uncertainty recall. Primary comparative inference: paired
block bootstrap by UTC days,10,000 draws, fixed seed110; evaluate both 2-day and
4-day moving blocks and use the more conservative bound. Story outcomes are
assigned to the day of t_route_star; cross-day continuing event families remain
linked for dependence audit. Use the more conservative cluster/effective-size
estimate if families span blocks. Also bootstrap complete adjudicated event
families as clusters, preserving all child phases, and take the minimum lower
bound (maximum upper bound) across day2/day4/family analyses for absolute and
comparative gates. Freeze seed/draw count/method before S20; S30 dev verifies
reference supply/dependence assumptions without changing the method. At S60,
using only frozen Code/Fly dev outputs, compute a conservative95% upper bound
q_dev_upper for paired discordance and the dev family/day design-effect estimate.
Required effective story count is max(1600,ceil((1.96+.842)^2*q_dev_upper/.01^2)),
with design effect=max(2,dev conservative family/day estimate) sealed before S70.
This is a predeclared formula application, not retuning or locked inspection.
Locked counts only test those frozen requirements; no post-hoc sample expansion.
Normal approximations above are planning only. Too few effective blocks/stories
or unresolved judge uncertainty means
UNDERPOWERED/INCONCLUSIVE, even when point estimates look excellent.

No redefining stories, expanding sources, extending/replacing locked data,
weakening gates or selecting only a favorable slice after outcomes. Underpower
is not a Fly win or a Fly quality failure. It opens only an owner-reviewed new
protocol/version, with a new future locked window; the old one remains disclosed.
Secondary curves,98% recall, latency and complementarity are descriptive and
cannot rescue the one primary comparison.

## 11. Numerical continue / pilot / kill decision

All values below require owner acceptance before freeze. No claims in D110.

1. **INVALID:** leakage, unequal input, invalid targets, noncausal evidence,
   missing resource accounting or unauthorized data invalidates the comparison.
   Repair through lifecycle/version review, not result selection.
2. **UNDERPOWERED / REFERENCE_NOT_READY:** any supply/reference/power/availability
   prerequisite fails. Report conditional descriptive results if allowed; no
   comparative continuation and no Stage 2 approval.
3. **Useful radar gate:** selected dev-frozen point has conservative absolute
   recall lower bound>=.95 (including uncertainty sensitivity), >=50% reductions in gross
   calls, net calls, gross input tokens and net input tokens vs corresponding
   Route-All denominators; no budget violations; p90 credited route latency<=5min,
   >=95% ROUTE stories by 15min, CPU/RSS/decision-time ceilings pass. >=70%
   reductions on all four workload measures qualifies only as pilot-worthy
   evidence, not deployment or Stage 2 authorization.
4. **Fly continuation:** both qualified powered policies, and primary one-sided
  97.5% conservative paired lower bound for `Recall_Fly-Recall_Code`>=-.01;
   lower bounds for Fly's reduction improvement vs Code>=.10 on all four
   workload measures. Fly p90 latency must be<=Code + 60s; total measured CPU and
   RSS ratios<=1.10 (upper uncertainty bounds where measured). Unresolved CPU
   comparison prevents a resource-advantage claim and leaves continuation
   pending owner review; never assert a lower total cost using tokens alone.
5. **Kill Fly for this role:** powered valid result in which Code meets useful
   radar gates and dominates Fly (Code recall no lower, workloads/latency/CPU/
   RSS no higher, one materially better with supported bounds), or Fly has a
   supported failure of recall/resource safety. If neither qualifies, redesign
   the radar/source question; do not blame a weak Code to promote Fly. A powered
   result that does not establish continuation but does not establish dominance
   is NO_CONTINUATION_EVIDENCE, no Stage 2, not a forced winner.

No latency-only/post-hoc slice win, hybrid rescue or biological interest overrides
these rules. Any Stage 2 proposal needs an explicit owner decision plus a new
branchable-world fairness proof after accepted Stage 1 evidence.

## 12. Unresolved approval gates and exact next action

G1: owner/editor accepts remit, directories,24-DID roster and deterministic
selection/coverage rule. No claimed production-wide generalization.
G2: rights/retention/deletion plan and permitted $0 public access qualify;
sustained rate/storage/coverage still unproved.
G3: separately authorize metadata-only roster feasibility and bounded synthetic
multi-lane tape/mechanics revalidation; D108 actor allowlist stays unchanged now.
G4: owner accepts budgets, human judge availability/cost, complete reference audit,
minimum supply/power forecast and proposed 28-day locked duration.
G5: choose/pin Code grids, Fly mechanism/mapping/search, exact shared schema,
encoder numeric layout/runtime and downstream prompt/tokenizer artifacts.
G6: independent Rex/GPT accepts this design; a separate protocol-readiness/freeze
decision and sequential lifecycle approvals remain necessary.

**Exact next action: send D110 pushed commit SHA, this proposal, report, plan,
journal and checkpoint to independent Rex/GPT review. Remain S10 UNFROZEN.**
After that review, owner may authorize only a separately declared metadata-only
roster/rights/supply-mechanics prerequisite block (no labels/controllers). If
Bluesky cannot sustain a credible mixed frame, return an owner decision: accept
a scoped watchlist POC, amend source/method, or amend $0 for production source
access. No silent source switch, multi-source adapter or new capture in D110.
