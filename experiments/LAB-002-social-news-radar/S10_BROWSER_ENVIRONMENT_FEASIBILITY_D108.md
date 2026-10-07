# D108 — Browser environment feasibility

Date: 2026-10-07, Asia/Bangkok. Base: `26f2ee4327b4713b7f0296d91fc9429cc87fb908`.

LAB-002 remains **S10 / LAB_READY / UNFROZEN**. A5 remains **S99 archived**.
This is Stage 0 mechanics evidence, pending independent Rex/GPT review.

## Source choice and scope

Exactly three platform surfaces were reviewed from current official documents.
Only **Bluesky public AppView, Reuters author feed** is implemented/captured.
It is a real investment-news publisher's social surface, selected before any
post content was acquired, rather than a convenient unrelated community.

| Surface | Production fit | Permitted acquisition / cost | Mechanics / decision |
|---|---|---|---|
| Bluesky public author feed | Reuters supplies a credible narrow newsroom publisher lane; broader social discovery and useful story supply are unmeasured | Official public read host and unauthenticated author/thread methods; no account, credential, trial, credits or billing used in this proof | Select one bounded Reuters feed; stable AT-URI, CID, author metadata, cursor; local first-observed capture |
| X official timelines/API | Strong candidate for broad newsroom/trader coverage (business inference, not a measured supply comparison) | Developer credentials and pay-per-use credits; documented Posts read price $0.005/resource | Not run under $0 rule; owner must amend cost/access scope if X is production-mandatory |
| Reddit official listings/API | Relevant community conversation, but newsroom coverage/supply unmeasured | Authentication/approved access; commercial use can require a separate agreement; free installed-community Devvit is not a general newsroom listing entitlement | Not run; no qualified free commercial newsroom access established |

Free authorized credentials are not categorically forbidden by the repository.
The selected proof happens to need none. Signup alone is not the cost failure.
The $0 rule, no-trial/credit acquisition rule and no access-control bypass remain
binding. Selecting Bluesky here does not claim that it replaces X in production.

Official evidence:
- [Bluesky API hosts/auth](https://bsky.network/docs/api-directory/) and
  [public read limits](https://bsky.network/docs/rate-limits/): public cached host
  encouraged for public web use; numeric public-AppView quota unpublished.
- [Pinned author-feed Lexicon](https://github.com/bluesky-social/atproto/blob/2902aa224c4a82ad543e7a9096f2c601477b23d0/lexicons/app/bsky/feed/getAuthorFeed.json),
  [posts](https://github.com/bluesky-social/atproto/blob/2902aa224c4a82ad543e7a9096f2c601477b23d0/lexicons/app/bsky/feed/getPosts.json),
  [thread](https://github.com/bluesky-social/atproto/blob/2902aa224c4a82ad543e7a9096f2c601477b23d0/lexicons/app/bsky/feed/getPostThread.json) and
  [feed definitions](https://github.com/bluesky-social/atproto/blob/2902aa224c4a82ad543e7a9096f2c601477b23d0/lexicons/app/bsky/feed/defs.json).
- [X pricing](https://docs.x.com/x-api/getting-started/pricing),
  [access](https://docs.x.com/x-api/getting-started/getting-access),
  [timeline](https://docs.x.com/x-api/users/get-posts).
- [Reddit Data API terms](https://redditinc.com/policies/data-api-terms?hslang=en),
  [Developer terms](https://redditinc.com/policies/developer-terms),
  [Devvit API scope](https://developers.reddit.com/docs/capabilities/server/reddit-api).

Publisher identity was verified using `_atproto.reuters.com` DNS TXT and official
[Bluesky profile metadata](https://bsky.app/profile/reuters.com):
`did:plc:jbvnehrrdqoulco4rf5gxg5r`, handle `reuters.com`. Institutional fit is
supported by [Thomson Reuters News & Media](https://www.thomsonreuters.com/en/products-services/news-media).
No story text was used to pick the platform, author, view, action or window.

## Preliminary interface and equal budgets

[Plan](browser-environment-plan-d108.json),
[BrowserObservation schema](browser-observation-d108.schema.json),
[BrowserAction schema](browser-action-d108.schema.json) and
[mechanics adapter](browser_mechanics_d108.py) version: **d108-http-v0.1**.
These are development contracts, not Protocol V1 freeze.

Observation exposes platform/view, actor, stable item URI and revision CID,
bounded NFC text, author DID/handle, displayed/source time, AppView indexed time,
first local observed UTC/monotonic clocks, evidence-receive clocks, visible
engagement, URLs/hashtags/cashtags/numbers, native quote/reply/root URIs,
navigation/cursor/depth, coverage/error/loading fields and remaining action counts.
Strict schema validation happens before a successful tape row is appended.
No source moderation labels, semantic embeddings, LLM output, credibility or
News Value score is exposed.

Logical actions are NEXT_FEED, OPEN_ITEM, EXPAND_THREAD, BACK, SKIP and ROUTE.
START is internal initialization, excluded from the public action schema.
Targets must be present in the current observation; coordinate actions are rejected.
ROUTE writes a local mechanical evidence queue, without invoking an LLM/editor.

| Budget dimension | Preliminary common ceiling |
|---|---:|
| New visible items/view | 10 |
| Visible presentations/episode | 50 |
| Total public actions | 12 |
| OPEN / thread expansions | 2 / 1 |
| Navigation depth | 2 |
| ROUTE calls | 2 |
| HTTP requests | 6 |
| One response / total response bytes | 1 MiB / 5 MiB |
| Capture-loop wall / process CPU | 120 s / 10 s |
| Whole process peak working set | 128 MiB |

Newly acquired repeats consume presentation budget. BACK restores cached prior
evidence without a new acquisition/presentation charge; every public action
still consumes an action. Full-wall launch cost is measured separately from the
capture loop, which excludes interpreter/import/declaration startup. RAM peak
covers the whole process. HTTP/resource ceilings are preliminary; not a calibrated
Code/Fly contestant or a comparative CPU result.

## Causal capture and replay

The fixed script is position-based: START feed limit10; SKIP first; OPEN first;
EXPAND its thread; BACK; BACK; NEXT via recorded cursor; ROUTE first of the second
feed. It uses no semantic policy. Only four source requests are required.

This is an **HTTP feed/window environment**, not a rendered-browser viewport
attestation. It uses the same public feed/item/thread objects a browser client
can consume. Text, native metadata and native order are exposed by the bounded
adapter. Images/video, quote-body hydration, full DOM session mechanics and
raw mouse interaction are excluded. Repost/quote targets share stable native
post IDs; full repost-slot/context representation is deferred.

Availability begins when the full HTTP response is locally received. Source
createdAt and indexedAt remain metadata, never causal clocks. First-observed is
the first presentation of a URI in this episode; later revisions/engagement are
new evidence only at their later receive clocks. BACK restores prior snapshots.
Unobserved quotes, parents or linked articles are never fetched to repair earlier
states. The thread request is depth1/parentHeight0; at most root plus nine reply
posts enter the observation. Omitted/unavailable replies are counted.

Raw responses, receipts, local route packet and tape are retained outside Git.
New output directories/exclusive creation prevent overwrite; response files and
each append-only tape row are flushed/fsynced. SHA-256 chains and detached catalog
pins verify content. Failures append a terminal error event containing the attempt
and receipt; failed bytes and HTTP/transport/parse errors remain accounted. No
retry, source substitution, credential workaround or anti-bot evasion is allowed.

Replay reconstructs each accepted observation from retained raw responses and
the recorded action/receive clocks, checks schema, action/request agreement,
exact canonical observation bytes, raw hashes, chain and seal. Failure replay
verifies the recorded boundary; it does not recreate external network failure.
This proves only the **recorded path**, not a branchable world, arbitrary alternate
actions or comparisons between different live-news worlds.

## Measured mechanics evidence

One capture, no replacement attempt, four HTTP 200 responses, no credentials or
retries. Preflight source/schema/plan pins at 06:51:40.741505 UTC precede the
capture declaration at 06:51:50.671308 UTC and first request at 06:51:50.690120 UTC.
Last source receive is 06:51:53.530590 UTC (13:51:53.530590 Asia/Bangkok).

| Measured fact | Result |
|---|---:|
| HTTP requests / errors / retries | 4 / 0 / 0 |
| Accepted observations / public actions | 8 / 7 |
| Stable distinct post IDs | 20 |
| Acquired visible presentations | 22 |
| Item occurrences across all observations including cached re-presentation | 53 |
| Per-observation item counts | 10, 10, 1, 1, 1, 10, 10, 10 |
| OPEN / EXPAND / ROUTE | 1 / 1 / 1 |
| Peak navigation depth | 2 |
| Raw HTTP response bytes / tape bytes | 53,704 / 60,102 |
| Capture-loop wall / process CPU seconds | 2.8783269999548793 / 0.15625 |
| Whole CLI launch wall seconds including startup/shell | 3.3868753 |
| Peak working set / final working set bytes | 40,390,656 / 39,854,080 |
| Replay source requests / observation mismatches | 0 / 0 |

The thread action succeeded but returned the root only: **zero additional reply
items** were observed. This does not prove live nonempty reply extraction or full
thread coverage. Synthetic action tests exercise the bounded mechanics contract;
more active-navigation evidence remains Stage 2 work after its continuation gate.

Two fresh replay processes reproduce the same exact canonical observation bytes.
An additional audit forbids opening the HTTP transport during replay and passes.

- Observation SHA-256: `b84b5fee17d420fa22ad1b24c5ab4e0ccefa2b685d9174a797794141e29d467b`
- Final tape chain SHA-256: `18fb299982db5766b10937fbf9335e22b7f5868c3fca90d5d380c01c92efabfc`
- Tape file SHA-256: `dbc25d786d9f7535ce83ab1f8cdbf68730e121d9c636213cf969f6dce75f7227`

Runtime: CPython 3.14.4 / Windows / JSON Schema library 4.26.0 / Unicode 16.0.0.
No browser binary or session cookies were used. Provider deployment version is
unknown; the upstream pin is a reviewed Lexicon, not a server-version attestation.
Raw process CPU is descriptive and host-quantized; advertised timer resolution
is not empirical accuracy. No comparative cost/speed or newsroom economics claim
follows from this single probe.

The [source catalog](manifests/d108-browser-environment/source-catalog.json),
[external artifact catalog](manifests/d108-browser-environment/external-catalog.json)
and [checkpoint](manifests/d108-browser-environment/checkpoint.json) retain exact
paths/hashes and receipts. Full social bodies/tape/route packet remain exclusively
in the external `d108-capture-1` directory. Reproduction uses that sealed capture,
not a new live fetch: current feed bytes are mutable and need not match later.

From the repository root, using the recorded CPython/runtime, run:

```powershell
& "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe" experiments/LAB-002-social-news-radar/browser_mechanics_d108.py replay --output "C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\d108-capture-1"
```

## Verification, limits and exact recommendation

13 new mechanics tests pass; 89 existing social-radar tests pass with
`PYTHONPATH=src`. Both schemas pass their Draft 2020-12 meta-schema checks.
The causal audit verifies strict monotonic step order, every first-observed clock
<= evidence-receive <= step clock, stable first-observed metadata across all 53
item occurrences, exact cached BACK snapshots, matching preflight source/plan/
schema hashes and declaration-before-request chronology.

Independent internal technical review found missing failure tape boundaries,
missing runtime schema enforcement and loose START fields; all were fixed before
live capture. A subsequent source-identity enforcement issue was fixed with an
exact Reuters DID allowlist before output/network creation, plus capture handle/
host pins. Replay verifies script and both schema pins. This internal review is
technical assistance, **not Rex/GPT review approval**.

The first old-suite launch omitted PYTHONPATH and had one import error; rerunning
with the repository's documented path passed all 89 tests. No implementation was
changed to fix that invocation error. Earlier startup tool outputs truncated the
large cumulative decision log; the investigator completed all 1,904 lines in
bounded chunks. D107 pins were verified before acquisition. An FT-domain DNS
metadata lookup returned NXDOMAIN before selection; no FT data was acquired.

Final catalog verification found one investigator X-timeline documentation hash
transcription error. The original catalog/body were preserved; a separate correction
receipt records the actual retained-body hash verified by three hash tools. The
committed source catalog retains both the original claim and actual hash. No
source body was refreshed, and this does not affect the captured social tape.

Some older ROADMAP/LAB_CHARTER sections still use stream/historical terminology.
D107/current_state and the appended D107 decision explicitly supersede the old
archive-first prerequisite; D102–D106 evidence is preserved rather than rewritten.

The evidence is bounded development-only forever. Provider-global completeness,
changes between requests, original publication availability, sustained rate-limit
or uptime behavior, long-run memory, useful story supply and editorial recall
remain unestablished. Cached public API data can be delayed. Local fsync and
hashes are not OS WORM or an empirical crash/power-loss guarantee.

Public API read access is not a commercial republication license. Raw evidence
is not published; valid content-deletion requests must be handled in external
storage, with a redaction/purge receipt and invalidation of affected replay claims,
consistent with [Bluesky developer guidelines](https://bsky.network/docs/developer-guidelines/).
No paid content, linked full articles, credentials or locked data were opened.

Return this checkpoint to **independent Rex/GPT review**. If accepted, authorize a
separate S10 Stage 1 protocol-design block: choose a business-valid mixed discovery
frame/supply plan without changing platform silently, equivalent recorded feed
observations, deterministic bounded preprocessing, reference/split definitions
and equal contestant budgets. Controller calibration must wait for that review
and the lifecycle/protocol authorization appropriate to its state. Do not jump to
active-navigation Stage 2: branchable-world fairness is still open. X access/cost
is an owner decision if production requires that platform.

No Code/Fly tuning or implementation, semantic labeling, benchmark, multi-source
adapter, Protocol freeze, S20, locked evaluation or A5 work occurred in D108.
