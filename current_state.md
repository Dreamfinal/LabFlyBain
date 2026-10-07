---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d106_contract_survey_complete_history_incompatible_owner_decision_pending
last_updated: 2026-10-07
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**LAB-002 remains S10 / LAB_READY / UNFROZEN. A5 remains archived at S99.**

D-106 completed the bounded contract/source-resolution research block.
**Bluesky-hosted Jetstream v2 is INCOMPATIBLE with D102 exact strict-prefix 48h
historical replay under the reviewed public contract.** Latest-version retention
and physical compaction remain explicit; no consumer-accessible pre-compaction
generation/full-history guarantee was found. No archive request/download followed.

Key creation mechanics through the official OAuth account UI are documented and
the service is described as free. Numeric byte allowance and explicit no-payment,
no-paid-trial/no-promotional-credit terms remain **UNKNOWN / UNVERIFIED**; no key
was created/tested. Authentication failures do not establish a paid service.

Exactly two alternate candidate families were surveyed: GH Archive raw hourly
JSON and HN Firebase/Algolia. Neither meets the complete history/order/time
contract. No semantic dataset, labels or source switch was opened. The D106
matrix recommends prospective append-only first-observed capture as a fallback
**for explicit owner/Rex decision only**; it has not started and canonical D102/
D103 strategy remains unchanged and blocked. Stay S10 / UNFROZEN, A5 S99.

D-105 independently accepts D-104 as a correctly bounded prerequisite blocker.
The unauthenticated 401 result is consistent with hosted replay requiring an API
key, but it is **not evidence that the service is paid**: pinned/current upstream
documentation describes Jetstream v2 as a free hosted service. Zero-dollar
credential/quota mechanics still need operational verification.

The more important blocker is scientific. Upstream explicitly stores only the
latest record version, does not keep full record history, and compacts sealed
segments (default steady-state cadence 4h), physically removing superseded
create/update rows. No public replay contract reviewed in D-105 exposes a
pre-compaction generation selector. Therefore D-102's exact 48h strict-prefix
first-observed replay is **not established and should be treated as incompatible
with the hosted archive unless an explicit retained-generation/full-history
contract is found**.

Do not spend the next block downloading 48h merely because an API key becomes
available. Resolve the history contract first. D-103's no-oracle boundary remains
unchanged.

D-104 attempted the first D-102/D-103 archive prerequisite and stopped with
evidence. Both public v2 hosts reject POST planSnapshot for seq (0,4096] and
GET listSegments?limit=1 with HTTP 401 `invalid bearer credential` (4/4).
No historical payloads/replay, 48h window, supply sizing or labels were opened.
The documented API key was absent in Process/User scopes; zero-dollar archive
entitlement remains unverified, not proven paid. Official pinned design also
describes compaction removing superseded create/update payloads, so retained
strict-prefix historical causality needs separate proof even with a key.

The owner-directed archive-feasibility stop rule is active. D-102's strategy and
D-103's no-oracle boundary remain the requested plan; no alternate source,
current-state snapshot or semantic shortcut is substituted. Read D-104 report,
journal and checkpoint before resuming.

D-101 remains accepted independent evidence: the 1,200-second live source-health
run passes the local >=0.99 connected-coverage proposal, deterministic replay is
reproducible, but clustering quality remains below proposal and the sealed
two-issuer primary reference is empty.

D-102 changes the LAB-002 execution strategy without resetting prior evidence:

> **Live tests the pipe. Historical sealed replay tests the brain.**

D-103 adds the owner-corrected product boundary without undoing D-102:

> **Code/Fly must decide what deserves LLM attention from cheap causal evidence
> themselves. No LLM, pretrained semantic embedding, or answer-like News Value
> score may pre-read the stream before the radar decision.**

News Value theory is hidden teacher/evaluation truth. It guides
ROUTE/WATCH/IGNORE judging and failure diagnosis, but it is not a runtime
contestant input. Code and Fly must receive the same evidence-only encoding.

## D-102 strategy

Primary scientific source candidate:
**Bluesky Jetstream v2 sealed archive**.

Historical scientific semantics:
- replay one bounded sealed sequence range;
- event order/resume identity = Jetstream monotonic sequence;
- first-observed causal story time = archived witnessedAt;
- time / legacy time_us = provider/display metadata only;
- local replay/download time = compute-cost measurement only;
- no mutable current AppView response or future hydration;
- strict prefix causality: state at sequence N can use only events at or before N.

Live Jetstream remains a separate health/mechanics lane for availability,
reconnect/resume and storage behavior. D-101 already provides one bounded
99.8222% local health PASS. Live windows no longer need to contain reference
stories for LAB-002 to progress.

## First historical feasibility window

D-102 proposes one deterministic recent **fully sealed 48-hour** development
window.

Before semantic labels are opened:
1. pin the archive sealed tip and source/version;
2. set the end to the latest fully sealed witness boundary available at declaration;
3. set the start to end minus 48 hours;
4. resolve and pin the historical sequence bounds;
5. pin planner responses/filters/hashes.

Do not inspect several windows and choose a news-rich one.

Once opened, the D-102 48-hour window is permanently development-only and can
never be reused as locked evaluation.

Historical replay may run faster than real time. All temporal logic must use the
historical causal clock, not CPU wall time.

## Why the replan is necessary

D-101's live experiment is valid but has:
- 28,757 scored English cards;
- **0 primary cards** from the two sealed issuer DIDs;
- **0 primary ROUTE stories**;
- global conservative pair precision **0.8413685602720745 < 0.90**.

Waiting for another live interval can therefore spend wall-clock time without
creating a scientific denominator. Historical replay removes that dependency
while preserving causality.

D-101 clustering/reference failures are not erased. They become development
inputs for the new historical design.

## Reference-supply rule

Before labels on the fixed historical window, compare predeclared business
surfaces using metadata/workload only, for example:
- official issuer DIDs;
- predeclared financial/news source DIDs;
- vetted issuer-owned disclosure endpoints;
- separately reported third-party residual.

Allowed selection evidence:
event/card volume, distinct DIDs, link/no-link/revision counts, storage/replay
volume and other deterministic metadata.

Forbidden for surface/window selection:
ROUTE labels, story quality, clustering score, Code/Fly output or future outcomes.

The goal is the smallest business-relevant reproducible surface with practical
review workload and plausible >=30 unique ROUTE stories in a fixed duration.

## Quality discipline

Do not run another pair-precision-only tuning loop on previously labeled data.

On the new historical development window measure jointly:
- within-cluster pair precision, proposal >=0.90;
- reference-story fragmentation, proposal <=0.20;
- scoped story coverage;
- actual reference/adjudication workload;
- unique ROUTE-story supply.

High precision obtained by making nearly every item a singleton is not sufficient.

## Exact next action

Stay in **S10 / UNFROZEN**. Return D106 for independent Rex/GPT and owner review.

1. Review the D106 report, matrix, source catalog, journal and checkpoint. Hosted
   Jetstream history FAIL is separate from UNVERIFIED zero-dollar key terms.
2. Owner/Rex must explicitly decide the next source/strategy. D106 recommends
   prospective first-observed capture on the existing live source as fallback,
   with a separately declared scope/causal clock/window/gap/durability plan before
   capture. Minimum wait is 48 elapsed hours after that future declaration plus
   setup/sealing/QA. This is a recommendation, not approved execution.
3. Do not resume hosted historical downloads unless new explicit consumer
   retained-history/full-payload evidence reverses the D106 contract gate AND
   the project's zero-dollar entitlement is established. A key alone is insufficient.

No automatic source switch/capture, causal weakening, semantic labels, Code/Fly,
benchmark, locked evaluation, Protocol V1 freeze, S20 or A5 retuning.

## Authoritative evidence for next startup

- [D-106 contract/source resolution](experiments/LAB-002-social-news-radar/S10_CONTRACT_SOURCE_RESOLUTION_D106.md)
- [D-106 decision matrix](experiments/LAB-002-social-news-radar/manifests/d106-contract-source-resolution/decision-matrix.json)
- [D-106 source catalog](experiments/LAB-002-social-news-radar/manifests/d106-contract-source-resolution/source-catalog.json)
- [D-106 journal](journal/2026-10-07-d106-contract-source-resolution.md)
- [D-106 checkpoint](experiments/LAB-002-social-news-radar/manifests/d106-contract-source-resolution/checkpoint.json)

- [D-105 independent D-104 review](experiments/LAB-002-social-news-radar/S10_REVIEW_D105.md)
- [D-105 journal](journal/2026-10-07-d105-rex-d104-review.md)
- [D-105 checkpoint](experiments/LAB-002-social-news-radar/manifests/d105-rex-review/checkpoint.json)

- [D-104 archive prerequisite blocker](experiments/LAB-002-social-news-radar/S10_ARCHIVE_FEASIBILITY_D104.md)
- [D-104 journal](journal/2026-10-07-d104-archive-feasibility-blocker.md)
- [D-104 checkpoint](experiments/LAB-002-social-news-radar/manifests/d104-archive-feasibility/checkpoint.json)
- [D-103 no-oracle News Value replan](experiments/LAB-002-social-news-radar/S10_NEWS_VALUE_NO_ORACLE_REPLAN_D103.md)
- [D-103 machine-readable plan](experiments/LAB-002-social-news-radar/news-value-no-oracle-plan-d103.json)
- [D-103 journal](journal/2026-10-07-d103-news-value-no-oracle-replan.md)
- [D-103 checkpoint](experiments/LAB-002-social-news-radar/manifests/d103-news-value-no-oracle-replan/checkpoint.json)
- [D-102 historical replay plan](experiments/LAB-002-social-news-radar/S10_HISTORICAL_REPLAY_PLAN_D102.md)
- [D-102 machine-readable plan](experiments/LAB-002-social-news-radar/historical-replay-plan-d102.json)
- [D-102 journal](journal/2026-10-07-d102-historical-replay-first-replan.md)
- [D-102 checkpoint](experiments/LAB-002-social-news-radar/manifests/d102-historical-replay-replan/checkpoint.json)
- [Protocol V1 draft](experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md)
- [D-101 review](experiments/LAB-002-social-news-radar/S10_REVIEW_D101.md)

Earlier checkpoints reported unrelated untracked docs/, translations/,
third_party/ and journal/2026-10-06-s40-b5-technical-vr-smoke.md in the original
checkout. D106 used a clean clone, where these files were absent; it did not
inspect or recover them. Preserve/exclude them if working in the original checkout.
