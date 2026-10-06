---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d096_independent_d095_review_repair_required
last_updated: 2026-10-06
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**LAB-002 Social News Radar remains S10 / LAB_READY / UNFROZEN.**

D-095 is independently accepted by D-096 as bounded development evidence, not as
an S10 exit or Protocol V1 freeze. A5 remains archived at S99 without retuning.

North Star: **Minimize downstream LLM workload while preserving story recall.**

## Independently accepted from D-095

Fresh D-096 checks reconfirm:
- 37/37 social-radar tests PASS;
- all 15 committed D-095 artifact pins match;
- the pinned external validator reruns successfully on the original East evidence;
- 170,639 primary / 169,240 shadow events;
- 45,346 accepted assignments;
- 6,080 valid native reposts, 8 updates, 578 deletes;
- deterministic assignment SHA256
  `5cb09c9681dadac1fe16c7587ed26e5ec9e3ea78b89ac2764b3c5a160ed494e6`;
- connected wall fraction 99.4996% for the primary bounded run;
- upstream common-mode completeness remains UNKNOWN.

The fresh D-096 external validation receipt is hash-pinned in the D-096
checkpoint but remains outside Git with the raw evidence.

## Independent D-096 findings

### Clustering gate fails robustly

Independent reconstruction gives pair precision:

**0.45895497899894994**

against the unchanged proposed 0.90 gate.

Even treating every UNCERTAIN pair as SAME gives only:

**0.727196906720336**

Therefore the current clustering method is not freeze-ready and the gate must not
be weakened.

### Two-account rule is not demonstrated safe

The saved enriched single-account sample reconstructs exactly:
17 ROUTE / 14 IGNORE / 1 WATCH out of 32.

D-096 spot review finds some ROUTE labels are commentary/opinion rather than
clean first-observed new events. Therefore 17/32 is only a qualitative warning,
not a prevalence/recall estimate.

Durable conclusion: **single-source material must remain inside the hidden
reference universe** until a safer boundary is demonstrated.

### Source/cursor contract needs repair

D-095 used:
`wss://jetstream2.us-east.bsky.network/subscribe`

and observed no cursor/seq.

Fresh D-096 probe of:
`wss://jetstream.us-east.bsky.network/subscribe`

returns the v1-compatible JSON event with a monotonic cursor. Current Jetstream
documentation also offers stronger v2 sequence/witnessed-time semantics.

The current Clusterer still uses provider `time_us` for lexical recency,
two-account rolling eligibility and 5-minute buckets. Before freeze, declare one
first-observed causal decision clock. Prefer sequence cursor for resume/order and
captured local monotonic receive time for the experiment decision clock unless a
deliberate v2 witnessedAt contract is selected.

### Anchor/reference repair required

Development repair targets:
- broad/root/profile/channel URLs must not be decisive story anchors;
- short/generic exact text must not force merges;
- already-observed quote-target context should be available to blind audit when
  needed;
- the full active-unit judging design is operationally impractical at the D-095
  projected volume;
- business/reference universe must be contestant-independent, bounded and still
  preserve plausible single-source stories.

## Main evidence

- [D-096 journal](journal/2026-10-06-d096-independent-d095-review.md)
- [D-096 checkpoint](experiments/LAB-002-social-news-radar/manifests/d096-independent-d095-review/checkpoint.json)
- [D-095 report](experiments/LAB-002-social-news-radar/S10_DEVELOPMENT_FEASIBILITY_D095.md)
- [D-095 checkpoint](experiments/LAB-002-social-news-radar/manifests/d095-s10-development/checkpoint.json)
- [D-095 audit method](experiments/LAB-002-social-news-radar/S10_DEVELOPMENT_AUDIT.md)
- [D-094 Protocol V1 draft](experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md)

## Exact next action

Stay in **S10 / UNFROZEN**.

Run one separate bounded development repair/probe:

1. use a cursor-bearing canonical Jetstream source path and prove cursor resume;
2. move recency/eligibility/decision timing to the declared first-observed causal
   clock;
3. reject broad/generic URL anchors;
4. guard short/generic exact-text merges;
5. provide only already-observed quote-target context to blind audit;
6. preserve single-source material in the hidden reference universe;
7. define one practical contestant-independent investment-news/reference scope;
8. rerun blind cluster-quality audit and reference/replay sizing.

Then request another independent freeze-readiness review.

Do not freeze Protocol V1, choose the final locked duration, implement/tune
Code/Fly, or enter S20 until source/cluster/reference/split/tokenizer/calibration
and numeric gates are all explicit and reviewable.

## Concurrent-file boundary

Unrelated local `docs/`, `translations/` and
`journal/2026-10-06-s40-b5-technical-vr-smoke.md` remain outside D-096 and must
not be overwritten or staged by LAB-002 work.
