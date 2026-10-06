# D-096 — Independent Rex/GPT review of LAB-002 D-095

Date: 2026-10-06, Asia/Bangkok.
Reviewed commit: `b00682073a3adf47c72b262085c8c75e6ca1b4e7`.
State before/after: **LAB-002 / S10 / LAB_READY / UNFROZEN**.

## Disposition

**Accept D-095 as bounded S10 development evidence. Do not accept it as an S10
exit or Protocol V1 freeze.**

The D-095 conclusion to remain in S10 is independently upheld. The clustering
quality proposal fails materially, reference-story completeness is not
established, the hard two-account reference boundary is not demonstrated safe,
and full-duration replay/reference feasibility is unresolved.

No Code/Fly contestant, locked evaluation or newsroom-performance claim is opened.

## Repository / provenance review

Mandatory source-of-truth startup was rechecked against the D-095 repository
state. Local and remote main both resolve to
`b00682073a3adf47c72b262085c8c75e6ca1b4e7` with 0/0 divergence.

Unrelated local `docs/`, `translations/` and
`journal/2026-10-06-s40-b5-technical-vr-smoke.md` remain untracked and were not
read, modified, staged or used by D-096.

Fresh checks:
- social-radar tests: **37/37 PASS**;
- `git diff --check`: PASS;
- all 15 committed D-095 artifact pins in the checkpoint: exact hash PASS;
- D-095 external validator source SHA256:
  `cd23551ce16a8480cafdb0d35d40bd5c17fb0612c3da2d63bd96c5da27dc945c`,
  matching the evidence manifest.

D-096 reran that pinned validator against the original East primary/shadow raw
evidence and existing replay. The new external receipt is:

`rex-d096-validate-live-receipt.json`

SHA256:
`f8aa2055f83a0fede15a5141b188135f6c4e2e824253943bf1e0f302c8b687bc`

The validator exited 0 / status ok and independently reconfirmed:
- primary 170,639 events;
- shadow 169,240 events;
- frame hash chains valid;
- schemas valid;
- receive-monotonic metadata nondecreasing;
- 45,346 expected/emitted causal assignments;
- 38,680 creates;
- 6,080 valid native reposts;
- 8 updates;
- 578 deletes;
- zero invalid accepted reposts;
- assignment SHA256
  `5cb09c9681dadac1fe16c7587ed26e5ec9e3ea78b89ac2764b3c5a160ed494e6`.

The new receipt remains external; no social content is added to Git.

## Independent metric reconstruction

D-096 independently joined the saved blind-pass/adjudication files to the hidden
development map without using the project estimator.

Within-cluster final pair labels reconstruct exactly:

- exact: SAME 12 / DIFFERENT 1 / UNCERTAIN 19;
- URL: SAME 12 / DIFFERENT 20 / UNCERTAIN 0;
- other: SAME 18 / DIFFERENT 8 / UNCERTAIN 6.

Population-weighted conservative pair precision independently reconstructs to:

**0.45895497899894994**

The result is robustly below the proposed 0.90 gate. Even the intentionally
unfavorable-to-the-failure counterfactual that treats every UNCERTAIN pair as
SAME reaches only:

**0.727196906720336**

Therefore the clustering gate fails regardless of how the UNCERTAIN cases are
resolved. No threshold relaxation is justified.

The saved editorial outputs also reconstruct the reported financial-enriched
single-account sample exactly: 32 snapshots = 17 ROUTE / 14 IGNORE / 1 WATCH.

## Reference-label review boundary

The 17/32 result must remain a **qualitative safety warning**, not a quantitative
prevalence or recall estimate.

D-096 spot-checked all 17 final ROUTE snapshots after the mechanical audit.
Several are clearly commentary/opinion or linked analysis rather than a clean
new event at first observation. This does not invalidate D-095 because D-095
already declared the evidence same-model, enriched and non-prevalence. It does
mean Protocol V1 must tighten the editorial rubric and obtain a genuinely
independent reference process before using ROUTE counts as a numeric gate.

The durable conclusion is narrower:

> a hard two-account rule has **not** been demonstrated safe, so potentially
> material single-source cases must remain inside the reference universe.

Do not convert 17/32 into an estimated single-source story rate.

## New source/clock finding

D-095 used the numbered legacy host:

`wss://jetstream2.us-east.bsky.network/subscribe`

and observed no provider cursor/seq fields. Its reconnect therefore used a
three-second `time_us` overlap. That was correctly reported, but is not the
strongest current source contract available.

Fresh D-096 provider probes on 2026-10-06 found:

- `wss://jetstream.us-east.bsky.network/subscribe` returned event keys including
  **cursor** plus `time_us`;
- `wss://jetstream2.us-east.bsky.network/subscribe` returned the legacy event
  without cursor.

Current Jetstream documentation says the canonical service assigns a monotonic
per-event sequence/cursor; the v1-compatible JSON endpoint can resume from that
sequence, while `time_us` is a display/indexed timestamp that normally falls
back to witnessed time. The v2 endpoint additionally exposes witnessed time and
explicit stale-cursor behavior.

References checked:
- https://github.com/bluesky-social/jetstream/blob/main/docs/README.md
- https://github.com/bluesky-social/bsky/blob/main/packages/jetstream/README.md
- https://github.com/bluesky-social/jetstream-legacy

This creates a simple S10 repair opportunity without requiring a production
platform: prefer the canonical unnumbered Jetstream service and persist its
monotonic cursor, or deliberately choose v2 if its stronger witnessed-time/sync
semantics justify the added client complexity.

## Causal-clock review

The current development Clusterer uses provider `time_us` for:
- lexical recency window;
- two-account rolling eligibility;
- five-minute decision buckets.

Replay adds local `received_monotonic_ns` only after the cluster assignment.

That is acceptable for this bounded D-095 diagnostic because no accepted
assignment had a provider-time regression, but it is not a freeze-ready causal
contract. Current provider documentation distinguishes display/indexed time from
the monotonic cursor/witnessed time.

Before Protocol V1 freeze, one causal decision clock must be explicit. D-096
recommends:
1. use provider sequence cursor for resume/order where available;
2. use captured local monotonic receive time as the experiment's
   **first-observed decision clock** (or explicitly use v2 witnessedAt if the
   source contract moves to v2);
3. keep provider `time_us` as source metadata, not the sole causal window clock.

## Anchor repair findings

D-095 diagnostics support the following repairs without changing the failed
result:

### Broad canonical URLs
14 of the 20 URL-stratum DIFFERENT pairs share a root-path URL. A root/home,
profile/channel, tag/index or similarly broad URL should not be a decisive
strong story anchor.

### Short/generic exact text
The exact-text stratum has 19 UNCERTAIN of 32; 11 have zero informative tokens
on both sides and 16 have at most two. Exact text should not force a story merge
when the normalized text is too short/generic to identify an event.

### Quote context
A short commentary post may be clustered correctly through an observed quote
target while the blind judge sees only the comment text. The next audit should
include the **already observed causal quote-target snapshot** as context when
available. No later/future hydration may be used.

These are development repairs, not post-hoc changes to D-095 scores.

## Reference-workload blocker

D-095's own projection of 2,926–5,852 two-pass judge-hours per 24h demonstrates
that "judge every active cluster decision unit" is not a practical hidden
reference design.

Before more contestant work, S10 must define a bounded business/reference
universe that can enumerate ROUTE stories without making an LLM read the entire
social stream. The reference universe must be contestant-independent and must
retain plausible single-source material.

A useful next design question is whether LAB-002 V1 should deliberately scope to
one investment-news beat/surface, or use an independently enumerated positive
story registry plus sampled non-ROUTE/waste auditing. This must be decided and
frozen before locked acquisition.

## Exact next action

Stay in **S10 / UNFROZEN**.

Run one separate bounded repair/probe, not a benchmark:

1. switch the source candidate to a cursor-bearing canonical Jetstream path
   (minimal v1-compatible JSON path preferred first) and prove cursor resume;
2. move clustering/eligibility bucket timing to the declared first-observed
   causal clock;
3. reject broad/generic URLs as decisive story anchors;
4. guard short/generic exact-text merges;
5. expose only already-observed quote-target context to blind auditing;
6. keep single-source material in the hidden reference universe;
7. define a practical contestant-independent business/reference scope;
8. rerun blinded cluster-quality audit and sizing on development data only.

Do not lower the 0.90 clustering proposal to make the current method pass.
Do not freeze 6h+24h+24h yet. Do not implement/tune Code/Fly until the source,
cluster, reference and duration contracts are freeze-ready.
