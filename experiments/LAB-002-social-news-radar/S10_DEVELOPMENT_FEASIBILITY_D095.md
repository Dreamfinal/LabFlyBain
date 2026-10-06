# D-095 — LAB-002 S10 development feasibility

2026-10-06. Development evidence only. **S10 / LAB_READY / UNFROZEN.**

Local collection and deterministic replay work in this bounded shakedown.
**The current story unit is not ready to freeze:** conservative sampled pair
precision is **45.90%**, below the unchanged 90% proposal; a hard two-account
reference boundary would exclude 17 sampled trader-relevant first snapshots.
Global story fragmentation and a sufficient locked reference volume remain unknown.

## Acquisition and causal mechanics

Original analysis pair: two simultaneous legacy Jetstream East subscriptions,
2026-10-06 11:28:15–12:03:15 UTC (18:28:15–19:03:15 Bangkok).
Posts/reposts, 2,100 seconds, 300,000-message / 1,000,000,000-payload-byte limits.
Primary reconnects every 300 connected seconds with a three-second time cursor
overlap; shadow has no scheduled reconnect during the window.

An unnecessary West pair (also 35 minutes) and eight-second mechanics probe
were started after a stale Windows open-file directory Length reading. Actual
reads showed East healthy. Original East remains the analysis pair regardless
of outcomes; West is catalogued separately and excluded from clustering/sizing.

| Observation | Result |
|---|---:|
| Primary messages / shadow messages | 170,639 / 169,240 |
| Primary archived payload, including index/log | 218,131,125 bytes |
| Scheduled reconnects / high-water catch-ups | 6 / 6 |
| Identical raw replay frames / duplicate commit operations folded | 1,395 / 1,380 |
| Primary connected fraction of full wall time | 99.4996% |
| Shadow connected fraction | 99.9220% |
| Common interval unique commits, both streams | 167,383 |
| Differential missing commits inside common interval | 0 / 0 |
| Maximum local receive silence | 2.172 seconds |
| Provider cursor / seq fields present in event envelopes | 0 / 0 |

The common provider-time interval excludes three seconds at each edge.
Same-provider subscriptions can share omissions: upstream completeness stays
**UNKNOWN**. Six provider-time regressions were observed, consistent with overlap replay; no
regression remained in accepted assignments. Time jumps are anomaly indicators,
not proof of loss. Connected coverage meets the 99% proposal in this shakedown;
it does not authorize setting a future coverage_ok signal to true universally.

Frame/file hashes, previous-frame chain, monotonic receipt order, schema, counts,
and launch/current collector source pins passed independent mechanical validation.
The independently expected accepted event set exactly matches 45,346 emitted
assignments: 38,680 creates, 6,080 reposts, eight updates and 578 deletes.
Every accepted repost points to an earlier active observed English original with
matching CID and cluster; invalid accepted reposts: zero.

The contemporary provider documents separate the new format from the
[legacy Jetstream contract](https://github.com/bluesky-social/jetstream-legacy).
D-095 deliberately retains the legacy /subscribe and time_us surface rather than
silently moving to the [new Jetstream format](https://bsky.network/docs/jetstream/).
Both were checked on 2026-10-06.

## Cluster and blind quality evidence

Development parameters: declared-English original creates, 1,800-second lexical
window, weighted Jaccard 0.75, at most 64 evaluated lexical candidates.
Observed quote/repost targets, exact text and canonical URLs precede guarded
tags/lexical fallback. Conflicting strong anchors are isolated. These choices
remain unfrozen. No embedding, LLM or paid service participates in clustering.

38,680 originals produced 36,292 clusters; 35,198 (96.99%) have one original.
Largest original cluster: 57. Native reposts can make an original singleton a
multi-account attention cluster. Ever two-account eligible: 2,784 clusters;
eligible active five-minute create/repost units: 4,267.

65,011 native creates lack an observed active target and one has a target CID
mismatch. Unavailable targets mix pre-window, non-English and inactive originals;
there is no later hydration. This is a causal scope limitation, not a measured
provider-loss rate.

The complete within-cluster original pair population is stratified and sampled
by fixed SHA256 ranking, 32 pairs per stratum. UNCERTAIN counts as failure:

| Stratum | Population pairs | SAME / DIFFERENT / UNCERTAIN | Conservative precision |
|---|---:|---:|---:|
| Exact normalized text | 3,547 | 12 / 1 / 19 | 37.50% |
| Common canonical URL | 2,764 | 12 / 20 / 0 | 37.50% |
| Other within-cluster pairs | 5,117 | 18 / 8 / 6 | 56.25% |

Population-weighted conservative precision: **45.8955%**. Even treating all
UNCERTAIN pairs as SAME gives 72.7197%, still below the 90% proposal.
Per-stratum descriptive Wilson intervals are in the aggregate JSON; there is
no pooled binomial interval or population certification.

Of the 20 URL-stratum DIFFERENT pairs, 14 share a root-path URL and three share
a profile/channel path shape (overlapping counts). Of 19 exact-stratum UNCERTAIN
pairs, 11 have zero informative tokens on both sides and 16 have at most two.
These diagnostics support investigating broad URL and short-text guards;
they are not a complete semantic error taxonomy.

Cross-cluster retrieval found 73,639 candidate pairs; its fixed sample of 64 has
six SAME, 53 DIFFERENT and five UNCERTAIN. The six SAME pairs are fragmentation
evidence, **not six independently enumerated stories** and not a global
fragmentation rate. The <=20% reference-story fragmentation proposal is
**NOT ESTABLISHED**.

174 exact text hashes span multiple clusters, covering 594 originals: 147 groups
use only one account; 27 use multiple accounts; 26 include an anchor-conflict
assignment. Counts overlap. This exposes the same-account/conflict tradeoff;
it is not an estimate of story recall. Native repost copies do not inflate the
original-pair universe.

## Two-account rule

Only 5,079 clusters born early enough have 30 minutes of local follow-up:
4,505 remain single-account and 574 gain multiple accounts. The other 31,213
clusters are right-censored. There is also capture-start left-censoring.

Judges receive only the earliest received original snapshot:

| Sample stratum | Population clusters | Sample | ROUTE / WATCH / IGNORE / UNCERTAIN |
|---|---:|---:|---:|
| Single-account random | 4,505 | 32 | 0 / 2 / 19 / 11 |
| Multi-account random | 574 | 32 | 3 / 1 / 25 / 3 |
| Single-account financial enriched | 59 | 32 | 17 / 1 / 14 / 0 |

The hard rule reduces observed candidate volume, but 25/32 sampled multi-account
snapshots are IGNORE; noise-selection quality is not established.
Seventeen fully-followed single-account snapshots merit investigation under the
rubric and would fail the account boundary. This is material conditional loss
evidence. The enriched sample cannot estimate prevalence across all singletons
or a daily ROUTE rate. ROUTE is unverified investigation-worthiness; verified
single-source scoops remain **UNKNOWN**. Financial enrichment can inspect later
captured originals, but those originals do not enter the first snapshot or any
candidate processing.

Simplest S10 alternative to test: preserve single-source material in the
reference universe and use the existing unique-account signal as evidence
rather than as the sole hard reference exclusion. This checkpoint does not
freeze or implement a replacement eligibility rule.

## Reference process and limits

Two blind passes cover 160 pairs and 96 snapshots (307 distinct pair originals).
Pass A uses two fresh contexts over fixed alternating partitions; pass B uses
another context. All use configured worker / GPT-5.6 Luna high.
A fresh context explicitly adjudicates 32 pair and 25 editorial disagreements;
unresolved disagreements: zero. UNCERTAIN remains a final label where warranted.

The original full-packet pass A stalled without reviewable output and was
excluded operationally before consuming any labels. Its replacement used the
same sample/rubric, not outcome selection. No cluster IDs, strata, merge reasons,
thresholds or contestant output reached judges. This is an internal same-model
audit, not human/inter-model verification or Rex/GPT freeze approval.

Global reference story IDs, causal route-time adjudication across a full business
universe, and >=30 unique ROUTE-story sufficiency are not established.

## Sizing: single-window scenarios, not a daily forecast

| Quantity | Linear scenario |
|---|---:|
| Primary archive for 6h / 24h / 54h | 2.24 / 8.97 / 20.19 GB decimal |
| 24h English originals / clusters | 1.59M / 1.49M |
| 24h ever-eligible clusters | 114,542 |
| 24h eligible active five-minute units | 175,556 |
| Two passes, 30 seconds each per unit | 2,926 judge-hours |
| Two passes, 60 seconds each per unit | 5,852 judge-hours |

Judging scenarios exclude adjudication and do not imply that every decision
unit needs a separately repeated reference judgment. Story reuse and the
reference scope still require an explicit causal contract.

Two full replays give byte-identical assignments, documents, blind packets and
hidden maps. Fold+cluster elapsed times: 331.98 and 391.88 seconds. Those timings
exclude packet generation/comparator/health and standalone validation. Naive
54h scaling gives about 8.54–10.08 hours, with no established long-duration cost.

Observed process peak working set reached at least 2.04 GB during the first
replay on a 16.44 GB RAM host. This is a queried cumulative process peak, not
a certified final peak or a memory-scaling benchmark. Fold/cluster history and
active state remain unpruned; repeated per-frame file opens and index rebuilding
also limit extrapolation. Disk arithmetic alone does not make the 6h+24h+24h
split practical. Expected unique ROUTE volume and the >=30-story lower bound
remain null; the split remains unfrozen. Never extend locked duration after
seeing contestant outcomes.

## Disposition and exact next action

**Keep LAB-002 in S10. Do not freeze Protocol V1 or enter S20.**

Fresh Rex/GPT should independently review this report, code and pinned external
cases. Then perform a small, separate S10 repair/probe: guard broad URL/short-text
anchors, supply observed causal quote context where needed, preserve single-source
reference cases, and bound state/replay and reference workload. Declare the
business/reference universe and fixed duration before any locked acquisition.
Keep proposed numeric gates unchanged until explicit review; do not repair the
score by relabeling uncertain content or forcing Fly to win.

A5 remains archived at S99. No Code/Fly benchmark or locked evaluation exists.

Evidence: [aggregate](manifests/d095-s10-development/aggregate-report.json),
[checkpoint](manifests/d095-s10-development/checkpoint.json),
[mechanics receipt](manifests/d095-s10-development/mechanics-validation.json),
[replay receipt](manifests/d095-s10-development/replay-validation.json),
[audit method](S10_DEVELOPMENT_AUDIT.md), [reproduction](S10_REPRODUCTION.md).
Raw frames, mappings, texts, assignments and individual labels remain external.
