# D-106 — Contract/source resolution; historical source gate fails

Date: 2026-10-07, Asia/Bangkok. Base: `bf3a1fdd8ab34a47726924226f311c0e12f90070`.

**LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99.**
Bluesky-hosted Jetstream v2 is **INCOMPATIBLE with D102 exact strict-prefix 48h
historical replay** under the reviewed public contract. Neither of the two
alternate candidates qualifies. Recommend prospective first-observed capture as
an owner/Rex decision only; canonical strategy is unchanged and capture has not
started.

## Decision matrix for owner / Rex-GPT

PASS requires every mandatory source capability. UNKNOWN is not a pass.
FAIL describes fitness for D102, not whether a service is useful or paid.

| Lane | Access / cost | Causal order and clock | Historical payload | Pinning / reproducibility | Risks and verdict |
|---|---|---|---|---|---|
| A. Hosted Jetstream v2 | Official key UI through OAuth; service described as free; numeric byte allowance and payment/trial/credit conditions UNKNOWN | seq / witnessedAt documented; surviving rows retain ordering metadata | Latest version only; superseded create/update rows removed; no public old-generation selector found | Seq bounds, ETag and Range pin current served bytes; cannot recover removed versions | **FAIL / INCOMPATIBLE** for exact strict-prefix history; cost entitlement separately UNVERIFIED |
| B. GH Archive raw hourly JSON | Public direct HTTP route; no account/payment flow documented; byte allowance unreported; data retrieval NOT_RUN | Provider created_at; processing-hour files; no per-event witness clock or original observation-order guarantee | Real archived event JSON; full edit/delete and immutable generation coverage unestablished | Can list 48 hour files; exact observation-time 48h seal unestablished; no data hashes created | **FAIL contract gate**; possible polling gaps, latency, narrow technology scope, rights |
| C. HN Firebase / Algolia HN Search | Public routes; no payment flow documented; HN no current rate limit; HN Search 10,000 requests/IP/h; byte allowance unreported | Item creation time/id cannot order mutations or prove first observation | Mutable current items/index; no public full-version event history found | Date predicates fix creation-date range; payloads/search results remain mutable | **FAIL**; future content/score leakage, deletions, pagination, missing mutation history |
| D. Prospective first-observed capture | Published live WebSocket no-key/no-metering claim; operational capture $0/limits NOT_RUN; local resources required | Preserve original available source order plus append-only local receive sequence/clock; declare observation scope | Retain raw observed versions before later mutations | Future predeclared start/end and local hashes; gaps/durability need plan | **Conditional fallback only**; at least 48 elapsed hours plus setup/sealing/QA; no capture started |

Machine-readable counterpart: [decision matrix](manifests/d106-contract-source-resolution/decision-matrix.json).

## A1. Zero-dollar key contract

The official replay page links key creation to
[bsky.network/account](https://bsky.network/account/). The published account
bundle implements Atmosphere OAuth sign-in by handle, then Jetstream API Keys
with a label, expiry (30 days, 90 days, 1 year or Never), and a secret shown once.
The current operation is `internal.bps.apiKey.create` with label and optional
expiresAt. This is inspection of published frontend code, not a completed
authenticated workflow. No key was generated or tested.
[Captured official bundle](https://bsky.network/assets/js/f15a4280.67c1bf53.js)

No billing/payment/trial/credit flow was found in that account/key UI source.
This absence does not prove unconditional no-payment or no-credit eligibility.
Upstream describes hosted Jetstream as a free service, supporting the service-level
free claim. [Pinned design](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/docs/README.md#L7-L10)

Hosted replay HTTP requires a key. Metering counts compressed response bytes;
exhaustion uses 429/Retry-After and continuous quota refill. Range permits resume
without downloading prior bytes again. The published docs do not give a numeric
per-key allowance/refill rate, daily/monthly byte cap, payment-method promise,
paid-trial exclusion or promotional-credit exclusion. These fields remain
**UNKNOWN**. D104's 401 remains authentication evidence, never evidence of a paid
service. [Authentication and metering](https://bsky.network/docs/jetstream-replay/#authentication-and-metering)

| Required key field | D106 result |
|---|---|
| Creation mechanics | PASS documented; OAuth account UI, label/expiry; operational completion NOT_RUN |
| Free service | PASS service-level published claim |
| Numeric quota / byte allowance | UNKNOWN; qualitative byte metering only |
| Payment method required? | UNKNOWN; no flow found, no explicit no-payment guarantee |
| Paid trial / promotional credits? | UNKNOWN; no condition found, no explicit exclusion |
| Project-qualified $0 entitlement | **UNVERIFIED**, not claimed paid |

Obtaining credentials is unnecessary for this D106 history decision. A key would
not repair removed event payloads. No account mutation, provider contact or
authenticated archive probe was undertaken.

## A2. Retained historical generations — priority gate

Current upstream HEAD was resolved by `gh api repos/bluesky-social/jetstream/commits/HEAD`
to **8facdb4daab7fe5ce273f5f182f6eb0136054eb4**, the same pin reviewed in D105.
The design explicitly limits storage to the latest record version, replaces
earlier versions on update and physically removes superseded create/update rows
during compaction; steady-state default is 4h. Delete/account/identity/sync markers
remain. This is a published mechanism, not a measurement of hosted watermark or
of payload loss in a particular window.
[Retention/compaction contract](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/docs/README.md#L351-L367)

The consumer surface reviewed exposes:

| Endpoint | Historical selection inputs | Old-generation access |
|---|---|---|
| planSnapshot | kinds/DIDs/collections, afterSeq/beforeSeq | No generation, as-of payload revision or immutable snapshot ID |
| listSegments | limit, opaque pagination cursor | Current names/checksums/envelopes; pagination is not a generation selector |
| getSegment | name | No historical checksum/generation selector |
| getBlock | segment, blockIndex | No historical checksum/generation selector |

[Planner schema](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/lexicons/network/bsky/jetstream/planSnapshot.json),
[list schema](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/lexicons/network/bsky/jetstream/listSegments.json),
[segment schema](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/lexicons/network/bsky/jetstream/getSegment.json),
[block schema](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/lexicons/network/bsky/jetstream/getBlock.json).

Pinned handlers open the current segment by index and derive validators from the
file served; generation changes are handled to avoid splicing Range/block bytes,
not by resolving a requested historical file version.
[Segment handler](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/internal/xrpcapi/getsegment.go)
[Block handler](https://github.com/bluesky-social/jetstream/blob/8facdb4daab7fe5ce273f5f182f6eb0136054eb4/internal/xrpcapi/getblock.go)

The replay page's delivery/no-false-negative wording is not accepted as a full
pre-compaction payload guarantee: the same page states that sealed segments are
rewritten and consumers must re-list/check changed checksums. Combined with the
explicit retention contract, these guarantees concern rows available to the
planner/reader. They do not establish delivery of physically removed versions.
That interpretation is an inference, with the stricter full-history guarantee
unestablished. [Replay contract](https://bsky.network/docs/jetstream-replay/#segment-files-jss)

Finite absence-search scope: current official Jetstream, replay and self-host
pages; account page/bundle; pinned design; the four public lexicons above; and
segment/block serving handlers. No explicit consumer access to full pre-compaction
event history, retained historical generations, old segment-generation queries
or immutable superseded-payload snapshots was found in those surfaces.
Operator backup internals, seq/witness envelopes, ETags/checksums and API keys are
not consumer history contracts. This is a bounded public-source finding, not a
claim that no private provider arrangement can exist.

Inference example: create payload at seq10 is superseded at seq20 and physically
removed. A later request ending at seq15 cannot restore the seq10 evidence. A
fixed hash of the surviving file pins bytes, not the lost prefix. **Classify
Bluesky-hosted Jetstream v2 INCOMPATIBLE with D102 exact strict-prefix 48h replay**
unless new explicit provider/consumer evidence reverses this gate. No archive
request was made after this finding.

## B. Alternate candidate 1 — GH Archive direct hourly JSON

This candidate was chosen for its documented event archive, stable hour-addressed
retrieval route and raw payload format. No historical file or story was opened.
The provider publishes hourly gzip JSON containing GitHub API events, accessible
by direct HTTP; this route has no documented registration, payment, trial or
credit workflow. Quantitative download-byte allowance is unpublished in the
reviewed sources. BigQuery and cloud-account access were excluded. Access is
documented, with dataset retrieval untested in D106. [Provider](https://www.gharchive.org/)

Historical payloads are a strength, but the published collector assigns the
file hour from processing time and then writes each event without adding a
per-event receive/witness clock. It iterates API response order and suppresses
recently seen IDs. No contract in the reviewed provider surface establishes an
original total causal order or tie policy. Sorting IDs/created_at locally would
manufacture a replay order whose original observability has not been established.
The collector contains a missed-record warning, which demonstrates a possible
loss mechanism rather than measuring loss in a hosted interval.
[Pinned collector](https://github.com/igrigorik/gharchive.org/blob/f1f4200e4a14da266081697adda7f1119cc54c03/crawler/crawler.rb)

GitHub documents public-event latency of 30 seconds to six hours and a bounded
timeline. Thus event creation time cannot stand in for actual first observation.
Forty-eight named hourly files are a reproducible list, but their processing-hour
bins do not provide an exact 48h first-observed event-time boundary. Full
edit/deletion coverage and immutable retained object versions are also not
guaranteed in the reviewed contracts.
[Upstream Events contract](https://docs.github.com/en/rest/activity/events)

JSON source/actor/type/payload evidence could be encoded by Code/Fly cheaply,
without model preprocessing. Missing payload must remain missing; later GitHub
objects or linked webpages cannot repair past evidence. Open-source developer
discussion and announcements form a plausible narrow technology-news surface;
investment-wide fit and useful story supply are unestablished. No content-based
supply judging was done. Archived content may have third-party rights.
[Provider scope and rights](https://github.com/igrigorik/gharchive.org/blob/f1f4200e4a14da266081697adda7f1119cc54c03/README.md)

**FAIL for D102 exact strict-prefix 48h replay.** Main blockers are unproven
original observation order/time, completeness and retained-version contract.
Local hashes can preserve downloaded bytes, but cannot supply missing causal
history. No source switch or download is proposed under the unchanged contract.

## C. Alternate candidate 2 — Hacker News Firebase / Algolia HN Search

This is one candidate family, with an official item API and its published search
index. It was chosen because its documented community-news format and date-range
lookup could plausibly offer a bounded historical surface. No item/search data
requests were made.

The official HN API exposes public near-real-time data and documents no current
rate limit. The documented item route has no key/payment/trial workflow. It
describes an in-memory data dump with creation time, current item fields and live
changed-item IDs; no past-version event retrieval endpoint is documented.
An old item ID does not identify its originally observed payload or the order of
later edits/deletions. [Official API at pinned revision](https://github.com/HackerNews/API/blob/8a0528f538bca407c2ceeeefc9bee48bdb99c1c8/README.md)

Algolia's HN API supports date sorting and numeric created_at_i bounds, with a
published 10,000 requests/IP/hour limit. Its byte allowance is not specified in
the reviewed docs. These predicates select item creation dates, not immutable
event versions. Returned score, descendants, text or tree children must not be
retrospectively assigned to item creation time.
[HN Search API](https://hn.algolia.com/api)

Provider source corroborates the limitation: refresh reads the same item ID and
updates title/text/URL/score/deletion state; live-item filtering excludes deleted
or dead items. This is evidence of the published mechanism, not an attestation
that hosted deployment exactly equals repository HEAD.
[Pinned item model](https://github.com/algolia/hn-search/blob/e27760e09840a6fa3efc592649fceb89237e4c2f/app/models/item.rb)
[Pinned refresh worker](https://github.com/algolia/hn-search/blob/e27760e09840a6fa3efc592649fceb89237e4c2f/app/workers/hacker_news_realtime_crawler.rb)

Raw title/text/URL/author/parent evidence could support cheap deterministic
encoding at actual observation time. The provider identifies the service as
community news search, which establishes plausible format fit only; no story
count, ROUTE denominator or trader relevance was judged.
[Provider description](https://hn.algolia.com/about)

**FAIL for D102 exact strict-prefix 48h replay.** Mutable current items/indexes,
missing edit/delete history and absent event-version witness order are decisive.
Hashing current responses does not establish original prefix history. Public
access is documented; data retrieval and cost entitlement were not operationally
exercised, and no commercial credits, trial or billing account were used.

## D. Prospective first-observed capture — fallback only

**Recommendation for owner/Rex decision: consider a separately predeclared
prospective append-only capture on the existing Bluesky live source.** No capture
began in D106, and this recommendation does not amend D102's canonical strategy.

Advantages: retain observed create/update/delete payloads before later changes;
preserve local observation order and receive time; pin raw frames and hashes;
replay each captured prefix deterministically; retain the already-tested social
platform and the D103 evidence-only boundary. D101's bounded health evidence is
useful background, not a new completeness or crash-durability guarantee.

Live access and archive-key entitlement are separate contracts. Current official
docs state that the live WebSocket needs no key and is not metered. D106 did not
retest live access, quotas or prospective capture costs; the future plan still
needs a project-qualified $0 path without trial/credit/payment conditions and
local-resource accounting before capture.
[Live authentication/metering statement](https://bsky.network/docs/jetstream-replay/#authentication-and-metering)

Costs/risks: at least **48 elapsed hours after a future predeclared start**, plus
setup, declared warmup, sealing and integrity review. Start time has not been
chosen. Earlier 48h cannot be recovered this way; gaps, connection loss and crash
durability require declared handling; useful story supply and later locked-window
duration remain unknown. A development capture cannot later become locked data.

The required plan must preserve every locally observed frame/version with an
append-only local sequence, raw-byte/hash chain, local monotonic and UTC receive
clocks, source cursor/order/witness metadata where supplied, and gap logs.
Updates/deletions can change current folded state only forward in time. No
future hydration, LLM, embedding or answer-like score enters pre-radar evidence.

Exact local observed prefixes and provider-global completeness are distinct
claims. Prospective capture does not prove a complete historical provider stream.
Owner/Rex must explicitly approve the scientific observation scope and clock,
coverage/durability acceptance and deterministic window/gap rule before starting.
This would be a documented strategy choice; causal-prefix requirements must remain
binding and missing history cannot be replaced by a current-state snapshot.

## Recommendation and exact next action

There is **no qualifying historical source among the three reviewed lanes**.
Keep hosted archive acquisition stopped. Return this D106 research checkpoint for
independent Rex/GPT and owner review, including the unresolved free-key terms.
Recommend an explicit owner decision on a prospective fallback plan for the
existing live source, with first-observed raw retention and the same no-oracle
boundary. It needs a separately authorized declaration and integrity plan before
capture. Do not claim that recommendation is approved or starts acquisition.

LAB-002 remains S10 / LAB_READY / UNFROZEN, A5 remains S99. Existing protocol,
strategy JSON, runtime, tests, previous reports and labels remain unchanged.
No 48h download/declaration, semantic labels, supply judging, source switch,
Code/Fly work, benchmark, locked evaluation, Protocol freeze or S20 occurred.

## Evidence retention and reproduction

The [source catalog](manifests/d106-contract-source-resolution/source-catalog.json)
records 24 official/provider documents or source-code captures, exact URLs,
source revisions, byte lengths and SHA-256 hashes. Full public document/code
bytes remain outside Git under the catalog's external_root. No social dataset
was fetched. Root's 12 alternate-document GETs have bounded-response receipts,
request times and selected headers; the investigator's 12 Jetstream captures
retain URL/hash/size and capture date, with per-request clocks/status/headers
unavailable. That provenance limit is explicit in the catalog. Published frontend
code establishes UI mechanics only; no authenticated key-account terms were tested.

To reproduce: verify every retained original against catalog size/SHA-256; then
retrieve immutable raw GitHub URLs by the pinned revisions. For current HTML/JS,
capture any fresh response in a new external location and compare the contract;
do not overwrite originals or promise that dynamic page hashes will stay equal.
The catalog contains documentation/source URLs only. No reproduction step needs
an archive/data API call, signup, key or semantic stream inspection.

Mandatory startup was completed from repository files and referenced D101-D105
evidence. Local/fetched main and remote main matched the supplied D105 base;
the fresh clone was clean before edits. The investigator read full cumulative
DECISIONS.md. Internal investigator/reviewer work is technical assistance, not
Rex/GPT approval. Completion checks validate manifests/hashes, local links,
append-only DECISIONS, permitted diff scope and state invariants. Existing radar
tests are not rerun for a documentation-only change; no benchmark claim is made.
