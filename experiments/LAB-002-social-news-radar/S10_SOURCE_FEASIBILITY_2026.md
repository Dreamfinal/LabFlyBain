# LAB-002 S10 — Fresh 2026 source feasibility review

Date: 2026-10-06 (Asia/Bangkok)
Decision checkpoint: D-094
Status: **S10 development choice only; not Protocol V1 freeze**

D-097 amendment, 2026-10-07: the source candidate uses the canonical unnumbered
`wss://jetstream.us-east.bsky.network/subscribe` v1-compatible JSON endpoint.
Same-instance cursor is the inclusive resume/order key; local monotonic receive
time is the first-observed experiment clock. Provider `time_us` remains metadata.
The original D-094 proposals/probes below are historical. Source/continuity
receipts and limits are in [D-097](S10_REPAIR_PROBE_D097.md). The official
[Jetstream contract](https://github.com/bluesky-social/jetstream/blob/main/docs/README.md)
was checked again: cursors need not be contiguous, and the v1 endpoint may clamp
a below-floor cursor. Bounded same-source agreement cannot prove global upstream
completeness. No v2 client migration is selected.

## Question

Find the smallest social/community surface that satisfies the owner rule: required
experimental acquisition/reproduction access costs $0, the stream can be captured
causally, and replay can be made reproducible without an LLM or paid embedding
pre-reading every item.

## Bounded fresh-2026 review

| Surface | 2026 access finding | LAB-002 disposition |
|---|---|---|
| Bluesky / AT Protocol Jetstream | Bluesky operates public Jetstream live hosts. Current 2026 docs describe a public filterable live stream, first-party ingest time/cursor fields, and full-network public records. A local no-auth live probe succeeded on 2026-10-06. | **PASS as provisional S10 development source.** |
| Hacker News Firebase v0 | Official API remains public, near-real-time, and currently says there is no rate limit. Old items are current snapshots rather than a versioned historical content log. | **PASS as fallback**, prospective first-observed only; narrower community and less representative of social-news discovery. |
| Mastodon | Public/streaming timelines exist, but availability/authentication and visible federated coverage are instance-specific; public preview can be disabled. | **Do not select for V1**; weaker reproducibility boundary for a one-surface POC. |
| Reddit | 2026 Developer/Data API terms restrict business/monetized use absent permission/separate agreement, and platform API policy is evolving. | **FAIL owner $0/commercial-access constraint for this POC.** |
| Stocktwits | Developer page still says new API registrations are not being accepted while APIs/docs/terms are reviewed. | **FAIL current reproducible-access gate.** |

Fresh references checked:
- https://bsky.network/docs/api-directory/
- https://github.com/bluesky-social/jetstream
- https://github.com/bluesky-social/bsky/tree/main/packages/jetstream
- https://github.com/HackerNews/API
- https://docs.joinmastodon.org/methods/timelines/
- https://docs.joinmastodon.org/methods/streaming/
- https://redditinc.com/policies/developer-terms
- https://redditinc.com/policies/data-api-terms
- https://api.stocktwits.com/developers

These findings establish technical/access feasibility, not a blanket license to
redistribute user content. Raw social content should remain local experimental
evidence and normal source/provenance/copyright obligations still apply.

## Provisional source choice

Continue S10 development with **Bluesky Jetstream live** only.

Provisional feed:
- endpoint family: Bluesky-operated Jetstream live service;
- collections: `app.bsky.feed.post` and `app.bsky.feed.repost`;
- no likes in V1;
- original-post scope: records whose declared `langs` contains `en`;
- a repost counts only when its `subject.uri` resolves to an eligible original
  already observed in the local causal capture;
- no historical AppView snapshot is treated as first-observed evidence.

Why: it is a real social stream, exposes native repost activity cheaply, does
not require paid access for the live path, and can be captured prospectively
without semantic pre-reading.

## Causal capture semantics proposed for V1

For every accepted Jetstream event retain:
- Jetstream `time_us` as provider ingest/first-observed clock;
- Jetstream cursor/sequence field exactly as delivered;
- local monotonic receive timestamp for audit;
- commit operation, collection, DID, rkey/CID and required record fields;
- append-only raw-event hash chain or chunk hashes.

Use commit create/update/delete semantics idempotently. User-declared
`record.createdAt` is content metadata, not the acquisition clock.

Persist only the causal subset needed to reproduce the experiment; do not commit
raw user content to Git. Commit schemas, code, manifests, hashes and aggregate
evidence only.

## Live S10 mechanics probes on 2026-10-06

Probe A, posts only, 7.011 seconds:
- public WebSocket opened without auth;
- 207 post commits observed;
- 200 creates, 7 deletes;
- 200 unique DIDs;
- 107 records declared English;
- approximately 29.53 post commits/second during this short probe.

Probe B, posts + reposts, 20.008 seconds:
- 1,353 messages total;
- 743 post commits;
- 601 repost commits;
- 277 English post creates;
- 8 exact normalized-text duplicates;
- 56 English posts contained a canonical external URL through the tested extractor;
- 104 hashtag mentions;
- native repost record schema exposed `subject.uri` and `subject.cid`.

No post text or user identifier from these probes is committed. These are
mechanics/shape observations only, not benchmark data or newsroom-performance
evidence.

## Clustering lesson from the short probe

A deliberately simple lexical-only feasibility cluster on the 277 English posts
produced 272 clusters; only three clusters had more than one post (8 posts total,
largest cluster size 4).

This does **not** prove lexical clustering is bad; the window is far too short
for a quality claim. It does prove there is no basis to freeze text-similarity
alone.

The V1 design should therefore use the cheapest strongest anchors first:
1. native repost/quote target URI;
2. exact normalized-text hash;
3. canonical external URL;
4. hashtag/cashtag anchors;
5. bounded lexical similarity only as fallback.

Native repost volume was large enough in the short probe that discarding it
would throw away a major cheap attention signal.

## Why Protocol V1 is not frozen at D-094

Still required before S10 exit:
1. a longer bounded development capture to validate reconnect/coverage behavior;
2. blinded cluster-quality audit on the strong-anchor + lexical-fallback method;
3. final lexical threshold/window and cluster inactivity semantics;
4. proof that reference-eligible cluster volume is practical to adjudicate;
5. final dev/locked duration and payload-tokenizer pin;
6. owner acceptance of numeric continuation/kill gates.

Hacker News remains the documented fallback if Jetstream live continuity or
content-handling constraints fail the bounded development check.
