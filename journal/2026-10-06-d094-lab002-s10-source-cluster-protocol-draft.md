# D-094 — LAB-002 S10 fresh source review and Protocol V1 draft

Date: 2026-10-06, Asia/Bangkok.
Base commit: `59d0e8fcd867ef51aea85184ec29449dbd800d7f`.

## Intent

Continue only the exact LAB-002 S10 work opened by D-093:
- fresh 2026 $0/reproducible source review;
- smallest credible social/community source choice;
- cheap topic/cluster design;
- shared numeric signal design;
- blind editorial reference design;
- business metrics and numeric continuation/kill proposals.

Do **not** freeze Protocol V1 or enter S20 until development evidence is sufficient.

## Mandatory startup

Repository source of truth was read from:
- `AGENTS.md`;
- `current_state.md`;
- `ROADMAP.md`;
- `STATE_MACHINE.md`;
- `LAB_CHARTER.md`;
- `DECISIONS.md` D-093 boundary;
- `HANDOFF_PROTOCOL.md`;
- `experiments/LAB-002-social-news-radar/S10_PLAN_V0.md`;
- `experiments/LAB-002-social-news-radar/s10-plan-v0.json`;
- D-093 journal/checkpoint.

Git before work:
- working tree clean;
- HEAD `59d0e8fcd867ef51aea85184ec29449dbd800d7f`;
- `git fetch origin` completed;
- `main == origin/main`;
- divergence `0 0`.

Canonical state correctly remained **LAB-002 / S10 — LAB_READY**.

## Fresh 2026 bounded source review

The review was intentionally small and used current primary/provider documentation.

### Bluesky / AT Protocol Jetstream

Current Bluesky Protocol Services and first-party Jetstream documentation describe
a public live full-network/filterable stream. Current endpoint documentation
exposes provider ingest time/cursor fields and post/repost commit records.

A local live probe from the owner machine opened the Bluesky-operated Jetstream
WebSocket without authentication.

Disposition: **provisional S10 development source**.

### Hacker News

The official Firebase v0 API still documents near-real-time public data and
currently no rate limit.

Disposition: valid prospective fallback, but narrower than the intended
social-news radar. Historical item retrieval remains current object state rather
than a versioned causal content history.

### Reddit

2026 Reddit Developer/Data API terms restrict business/monetized use unless
separately permitted/agreed and reserve/alter access conditions.

Disposition: reject for this $0 commercial-newsroom POC.

### Mastodon

Public/streaming timelines exist, but visible federation surface, public-preview
availability and authentication requirements depend on the selected instance.

Disposition: do not select for V1 because the one-surface causal/reproducible
boundary is weaker.

### Stocktwits

The current developer page still states that new API registrations are not being
accepted during API/documentation/terms review.

Disposition: reject current V1 access path.

The exact URLs are recorded in
`experiments/LAB-002-social-news-radar/S10_SOURCE_FEASIBILITY_2026.md`.

## Local mechanics probes

No raw post text, handle, DID or social content was committed.

### Probe A — posts only

7.011 seconds:
- 207 post commits;
- 200 creates;
- 7 deletes;
- 200 unique DIDs;
- 107 declared-English records;
- approximately 29.53 post commits/second.

### Probe B — posts + reposts

20.008 seconds:
- 1,353 messages;
- 743 post commits;
- 601 repost commits;
- 277 declared-English post creates;
- 8 exact normalized-text duplicates;
- 56 posts with a canonical external URL under the feasibility extractor;
- 104 hashtag mentions.

A separate schema-only probe confirmed native repost records expose
`subject.uri` and `subject.cid`.

These numbers establish only access/schema/mechanics feasibility.

## Cheap clustering feasibility result

A deliberately basic causal lexical cluster was tried on the 277 English post
creates from Probe B using:
- normalization/stopword removal;
- URL/hashtag/cashtag anchors;
- bounded token candidate lookup;
- Jaccard fallback.

It produced:
- 272 clusters;
- only 3 clusters with >=2 posts;
- 8 posts total inside multi-post clusters;
- largest cluster size 4.

The window is far too short for a scientific clustering-quality estimate.
However, it is enough to reject an immediate freeze of **lexical similarity
alone**.

The development design now gives priority to:
1. native repost/quote target URI;
2. exact normalized-text hash;
3. canonical external URL;
4. hashtag/cashtag anchors;
5. bounded lexical similarity only as fallback.

The high short-window repost volume is direct evidence that native repost
activity should be preserved as a cheap first-class attention signal.

## Protocol V1 draft choices

Created:
- `experiments/LAB-002-social-news-radar/S10_SOURCE_FEASIBILITY_2026.md`;
- `experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md`;
- `experiments/LAB-002-social-news-radar/protocol-v1-draft.json`.

Key draft choices:
- Bluesky Jetstream live, posts + reposts, English originals, prospective only;
- social-attention eligibility candidate: >=2 distinct accounts within 30 min;
- shared 5-minute numeric signal: original count, repost count, unique accounts,
  unique external domains, novel-anchor fraction, idle time, cluster age,
  coverage state;
- Code gets a bounded temporal statistical baseline;
- Fly gets the same numeric stream and a habituation/re-novelty controller;
- current recommendation is to omit Code+Fly from V1 unless a deterministic rule
  is deliberately frozen before S20;
- hidden labels ROUTE/WATCH/IGNORE/UNCERTAIN with blind independent passes and
  hidden story IDs;
- Route-All means one downstream call for every eligible active cluster decision
  unit, using the same payload contract;
- repeated Fly/Code escalations remain workload and are not hidden by a cooldown;
- proposed primary business operating point is 95% Story Recall within 30 min.

Proposed numeric business gates, **not frozen**:
- continue-worthy: >=95% Story Recall 30m and >=50% workload reduction;
- pilot-worthy: >=95% Story Recall 30m and >=70% workload reduction;
- radar-path kill/redesign: no contestant reaches >=50% reduction at >=95% recall;
- Fly continuation requires declared non-dominance versus Code;
- decisive locked analysis should have >=30 reference ROUTE story IDs or be
  explicitly underpowered/inconclusive.

Proposed clustering/source gates, **not frozen**:
- collector connected-time coverage >=99% in bounded shakedown;
- blinded same-topic pair precision >=0.90;
- reference-story fragmentation <=0.20.

## Important design simplification

The shared signal draft does not precompute a large menu of velocity/z-score/
acceleration features.

Reason: that risks embedding the Code detector into preprocessing and creates
many degrees of freedom. Code and Fly should see the same small causal numeric
sequence and maintain their own temporal state.

This still permits strong Code: its temporal baseline/change detection belongs
inside the Code contestant and is calibrated on development only.

## Why state remains S10

Protocol V1 is **not frozen** because the following are not yet justified:
- reconnect/coverage behavior over a meaningful capture;
- lexical merge threshold/window;
- blind cluster-quality score;
- safety of the two-account eligibility boundary;
- final warm-up/dev/locked duration;
- final Code/Fly calibration search budgets;
- final hybrid inclusion decision;
- final reference adjudication details;
- exact tokenizer package/version;
- owner approval of the numeric gates.

No Code/Fly benchmark was implemented or run.

## Exact next action

Remain at **LAB-002 S10 — LAB_READY**.

Run a bounded development-only Jetstream capture using posts + reposts and the
provisional causal semantics. Use it to:
1. validate reconnect/coverage and idempotent event folding;
2. materialize strong-anchor + lexical-fallback clusters;
3. blind-audit cluster pair precision/story fragmentation;
4. audit whether the >=2-account eligibility rule hides material single-source
   stories;
5. size the reference workload and choose one fixed warm-up/dev/locked duration;
6. freeze exact lexical threshold/window, payload tokenizer, reference handling
   and Code/Fly calibration budgets;
7. obtain owner acceptance of the numeric business gates;
8. only then write/freeze LAB-002 Protocol V1 and transition S10 -> S20.

No locked data, contestant tuning or newsroom-performance claim is authorized by
D-094.


## Concurrent local-file note

During final QA an unrelated untracked file appeared after the clean startup:
`journal/2026-10-06-s40-b5-technical-vr-smoke.md`.

D-094 did not create, edit, stage, delete or rely on that file. It is deliberately
excluded from the D-094 commit so concurrent work is not overwritten.
