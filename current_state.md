---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d095_bounded_development_evidence_not_freeze_ready
last_updated: 2026-10-06
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**LAB-002 Social News Radar remains S10 / LAB_READY / UNFROZEN.**
D-095 completes bounded development evidence; it does not pass S10 exit gates.

A5 Habituation/Re-novelty remains archived at S99 under D-093. Its frozen result
and recommendation to park without retuning are preserved.

North Star: **Minimize downstream LLM workload while preserving story recall.**
Bluesky Jetstream is still only the provisional development source. The intended
path is cheap causal normalization/clustering → shared numeric signal →
Code/Fly attention radar → shortlist → LLM/editor investigation.

## Complete in D-095

- Bounded append-only posts/reposts acquisition, reconnect/time-cursor overlap,
  pinned raw JSON payloads and receipt timestamps.
- Idempotent fold, current-state/tombstone handling, observed CID-safe reposts,
  strong-anchor/guarded lexical development prototype.
- Two 35-minute East subscriptions: 170,639 primary / 169,240 shadow messages,
  six reconnects/catch-ups, 99.4996% primary connected wall fraction.
- Independent schema/hash/chain/source-pin and causal completeness checks:
  45,346 expected/emitted assignments; 6,080 valid reposts, eight updates,
  578 deletes; no invalid accepted repost.
- Two byte-identical replays for assignments/documents/blind packets/hidden map.
- Bounded blind same-model passes and explicit disagreement adjudication;
  cluster/eligibility/workload/storage/resource evidence; 37/37 tests PASS.
- Source/schema, hashes and aggregate manifests. Social text and labels are external.

## Findings and blockers

Conservative sampled pair precision is **45.90%**, below the unchanged 90%
proposal. URL-stratum precision is 37.50%; short exact content often lacks enough
context. Original-singleton fraction is 96.99%. Six SAME cross-cluster retrieval
pairs reveal fragmentation, but global reference-story fragmentation is unknown.

17/32 financial-enriched, fully-followed single-account snapshots are ROUTE and
would fail the hard account boundary. This is potential investigation loss,
not verified scoops or global prevalence. The random multi-account sample has
25/32 IGNORE; noise-selection quality is not established.

Common interval comparison has 167,383 matching unique commits and zero
differential omission. Common-mode upstream completeness remains UNKNOWN.
Cold-start/declared-English/active-target scope excludes many native reposts.

Single-window raw scenarios are 2.24/8.97/20.19 GB for 6h/24h/54h.
24h eligible-unit scaling implies 2,926–5,852 two-pass judge-hours before
adjudication. Fold+cluster takes 332/392 seconds for 35 minutes; queried process
peak reaches at least 2.04 GB with unpruned state/history. Full-duration replay
capacity and representative daily rates are not established.

Still incomplete: independent reference story IDs/causal route times and >=30
ROUTE-story sufficiency; business/reference scope; safe eligibility boundary;
bounded retention/replay; fixed split; final source/cluster/signal/payload/tokenizer
contract; Code/Fly calibration budgets; numeric gate acceptance and freeze review.
All D-094 protocol and business gates remain proposals.

## Read next

- [D-095 report](experiments/LAB-002-social-news-radar/S10_DEVELOPMENT_FEASIBILITY_D095.md)
- [D-095 journal](journal/2026-10-06-d095-lab002-s10-development-feasibility.md)
- [D-095 checkpoint](experiments/LAB-002-social-news-radar/manifests/d095-s10-development/checkpoint.json)
- [Audit method](experiments/LAB-002-social-news-radar/S10_DEVELOPMENT_AUDIT.md)
- [Reproduction](experiments/LAB-002-social-news-radar/S10_REPRODUCTION.md)
- [D-094 draft](experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md)
- [D-094 source review](experiments/LAB-002-social-news-radar/S10_SOURCE_FEASIBILITY_2026.md)
- [D-093 background](journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md)

## Exact next action

Stay in **S10**. Fresh Rex/GPT runs mandatory startup, verifies D-095 provenance,
and independently reviews report/code/bounded external cases. Then run a small,
separate S10 repair/probe of broad URL and short-text anchors, observed causal
quote context, preservation of single-source reference material, bounded
state/replay, and practical reference/business scope. Declare and validate
one fixed duration and full reference process before locked acquisition.

Do not weaken the gates or exclude inconvenient single-source ROUTE material to
improve the score. Freeze Protocol V1 and enter S20 only after every exit item
is explicit and independently reviewed. No Code/Fly tuning, locked evaluation,
LLM pre-reading of every social post, paid acquisition/embedding, or A5 retuning.

## Concurrent-file boundary

Unrelated untracked VR smoke journal, docs/ and translations/ were preserved and
excluded from the D-095 commit. The VR journal hash remains
`EF5791DDF3594E6E0493093EDAFC2D1C12D479B3D35E0F2B9E788135A6B7E026`.
Extra West mechanics captures from a Windows directory-size diagnosis mistake
are separately pinned and excluded from analysis; the original East pair is used.
