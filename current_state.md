---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d098_independent_d097_review_reference_scope_repair_required
last_updated: 2026-10-07
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**LAB-002 remains S10 / LAB_READY / UNFROZEN.**

D-098 independently accepts D-097 as reproducible bounded development repair
evidence, but not as an S10 exit or Protocol V1 freeze. A5 remains archived at
S99 without retuning.

North Star: **minimize downstream LLM workload while preserving scoped story recall.**

## Independently accepted from D-097

Fresh D-098 checks reconfirm:
- social-radar tests: **62/62 PASS**;
- committed D-097 artifact pins: **43/43 exact**;
- external D-097 catalog pins: **306/306 exact**;
- canonical cursor-bearing source and local first-observed decision clock;
- deterministic cursor resume/redelivery/catch-up mechanics;
- fresh D-098 canonical replay reproduces all four D-097 content outputs exactly.
Independent pair reconstruction also matches D-097 exactly:
- exact: 26 SAME / 3 DIFFERENT / 3 UNCERTAIN;
- URL: 16 SAME / 16 DIFFERENT;
- other: 28 SAME / 4 DIFFERENT;
- cross retrieval: 7 SAME / 52 DIFFERENT / 5 UNCERTAIN;
- conservative precision: **0.7649602900552486**;
- all UNCERTAIN as SAME: **0.7878409875690607**.

The unchanged proposed clustering gate is **0.90**, so current clustering still
fails robustly. No score/gate relaxation is authorized.

The fresh D-098 external review receipt is:
`rex-d098-review-receipt.json`
SHA256:
`552088cdd25bfde4a785cdbf2fbd6e0a58fced8d8500026d3ef4d149137907d6`.

## New D-098 findings

### Precision alone is no longer enough

The repair improves within-cluster pair precision, but the singleton-cluster
fraction rises to **97.9191%**. More aggressive splitting can increase precision
while worsening story fragmentation.

Global reference-story fragmentation/recall remains unmeasured. The next
cluster-quality decision must measure merge precision and story fragmentation
together, not run another pair-precision-only tuning loop.
### Remaining URL-anchor defect

D-098 inspected the final URL false merges. Fourteen of the sixteen
URL-stratum DIFFERENT pairs share one or more
`bsky.app/hashtag/...` navigation URLs.

These source-internal hashtag pages are still treated as decisive specific URLs.
Recurring live/stream surfaces are another observed false-merge class.

Repair these only in a new declared development block and validate them on a new
blind development sample. Do not rescore D-097.

### Coverage gate must separate two questions

D-097 primary connected fraction is 97.4758%, but that lane deliberately forces
three reconnects.

D-098 reconstructs:
- initial handshake: about 1.268 seconds;
- forced reconnect gaps: about 3.987 seconds total.

These explain essentially all primary downtime.

The continuous shadow records **99.3858%** connected-wall coverage.

Keep the 99% standard, but before freeze measure separately:
1. steady-state connected coverage on a sufficiently long non-forced lane;
2. forced-resume correctness through redelivery/catch-up/differential-loss evidence.

Upstream completeness remains UNKNOWN regardless of these local measures.
### Reference surface needs business-scope repair

D-097's useful reference principles remain:
- contestant-independent enumeration;
- preserve single-source/no-link material;
- story IDs independent of predicted clusters;
- first local causal ROUTE time;
- fixed residual discovery/waste samples;
- scoped recall only.

But the proposed complete frame
`author DID in issuer roster OR links issuer root domain`
is not ready.

The label-free ten-domain probe has 28 exact-deduplicated matches in 35 minutes;
27 are amazon.com links from four authors. D-098 bounded spot review finds those
sampled Amazon matches are affiliate/product promotion, not Amazon corporate
disclosure.

The probe also covers literal text URLs only. It does not establish facets/embed,
official issuer DIDs, no-link cards or revision volume.

Before labels, split the surface:
- **primary issuer-owned lane:** verified/predeclared official issuer DIDs and
  optionally vetted issuer-owned IR/news endpoints;
- **third-party domain-link lane:** residual/discovery evidence unless a separate
  deterministic inclusion rule is justified.

Do not union arbitrary root-domain links into the complete positive reference frame.
## Main evidence

- [D-098 journal](journal/2026-10-07-d098-independent-d097-review.md)
- [D-098 checkpoint](experiments/LAB-002-social-news-radar/manifests/d098-independent-d097-review/checkpoint.json)
- [D-097 report](experiments/LAB-002-social-news-radar/S10_REPAIR_PROBE_D097.md)
- [D-097 reference design](experiments/LAB-002-social-news-radar/S10_REFERENCE_DESIGN_D097.md)
- [D-097 checkpoint](experiments/LAB-002-social-news-radar/manifests/d097-s10-repair/checkpoint.json)
- [D-096 review](journal/2026-10-06-d096-independent-d095-review.md)

## Exact next action

Stay in **S10 / UNFROZEN**.

Run one separately declared **reference-volume + joint-cluster-quality** block:

1. create a metadata-only official issuer DID / issuer-owned disclosure manifest
   with deterministic public provenance;
2. measure primary-lane cards, no-link cards, revisions and third-party residual
   volume before labels;
3. run a longer canonical steady-state source lane for the unchanged >=99%
   connected-coverage test, while keeping forced-resume testing separate;
4. predeclare cheap URL/navigation repair, including Bluesky hashtag navigation
   and recurring live/index surfaces;
5. collect a **new development interval** and build an independent scoped story
   reference;
6. measure both cluster pair precision and reference-story fragmentation/coverage;
7. measure actual reference/adjudication workload and whether >=30 unique ROUTE
   stories is plausible;
8. only then choose the fixed dev/locked duration and request freeze-readiness review.
Do not implement/tune Code Radar or Fly Radar, acquire locked evaluation data,
freeze 6h+24h+24h, lower the 0.90 clustering proposal, expand to more sources,
use paid embeddings/LLM preprocessing, or retune A5.

## Concurrent-file boundary

Unrelated local `docs/`, `translations/` and
`journal/2026-10-06-s40-b5-technical-vr-smoke.md` remain outside D-098 and
must not be overwritten or staged.
