# D-098 — Independent Rex/GPT review of LAB-002 D-097

Date: 2026-10-07, Asia/Bangkok.
Reviewed commit: `7a8cd524bb4ab23fe1cc45a993d041a41c46f5ce`.
State before/after: **LAB-002 / S10 / LAB_READY / UNFROZEN**.

## Disposition

**Accept D-097 as reproducible bounded S10 repair evidence. Reject Protocol V1 freeze and S10 exit.**

D-097 genuinely repairs the source/cursor/decision-clock contract and improves
the cheap clusterer, but the declared clustering precision proposal still fails,
global story fragmentation is still unknown, the reference universe is not yet
business-valid, and full-duration source/reference feasibility remains open.

No Code/Fly implementation, locked acquisition, S20 transition, gate weakening
or A5 retuning is authorized by D-098.

## Startup / repository boundary

Mandatory repository startup was repeated from source of truth. Local HEAD and
`origin/main` both resolve to the reviewed commit with 0/0 divergence.
The unrelated untracked `docs/`, `translations/` and VR smoke journal remain
outside LAB-002 and were not modified, staged, deleted or used.

Serena's global active project had been switched by concurrent work to ITR2Thai,
so D-098 used RDC Local/read-only GitHub operations for LabFlyBain rather than
risk a cross-project semantic edit.## Independent reproduction checks

Fresh D-098 checks:
- social-radar suite: **62/62 PASS**;
- D-097 committed artifact pins: **43/43 exact**;
- D-097 external artifact-catalog pins: **306/306 exact**;
- committed diff check: PASS;
- D-097 final external checkpoint receipt hash matches its checkpoint.

D-098 also performed a fresh end-to-end replay from the original D-097 canonical
primary/shadow archives into a new external directory:
`rex-d098-canonical-replay`.

The four required replay outputs independently match D-097 byte-for-byte:
- assignments: `dd62aefdd52070e50c38c324bc9823b9be58e5fe222fbf22803447e1f83d703f`;
- documents: `e79bfede984a68fb56a83f5aa00069735392627ffcfa824dc8b8c2a4254bb15`;
- blind packets: `6cbeaca518d75af6985b26a9935caffecd75138a6ae0e649bc61fe4cffb361ed`;
- hidden map: `16dce80f11089b4bb46f2c99229b6bd163027357d777c5c4defc329cc489d1f1`.

The replay again uses `received_monotonic_ns` for the causal decision clock and
provider cursor for primary/shadow comparison. No label or contestant output is
input to acquisition, folding, clustering or replay.

A machine-readable external D-098 receipt records these checks:
`rex-d098-review-receipt.json`,
SHA256 `552088cdd25bfde4a785cdbf2fbd6e0a58fced8d8500026d3ef4d149137907d6`.## Independent pair-audit reconstruction

The D-097 pre-label contract fixes seed `d097-v1`, 32 pairs per within-cluster
stratum, 64 cross-retrieval pairs, two blind passes and the unchanged 0.90
proposal before labels.

D-098 independently joins the pinned replacement/pass/adjudication files to the
repaired D-095 hidden map. It reconstructs exactly:

- exact: 26 SAME / 3 DIFFERENT / 3 UNCERTAIN, population 1,767;
- URL: 16 SAME / 16 DIFFERENT, population 1,830;
- other: 28 SAME / 4 DIFFERENT, population 3,643;
- cross retrieval: 7 SAME / 52 DIFFERENT / 5 UNCERTAIN;
- seven initial disagreements, all seven explicitly adjudicated.

Population-weighted conservative precision independently reconstructs to
**0.7649602900552486**. Treating every UNCERTAIN as SAME reaches only
**0.7878409875690607**.

Therefore the unchanged **0.90 clustering proposal fails robustly**.

The improvement from D-095's 45.90% is directionally credible: the repair was
predeclared and the fresh audit is deterministic, with no score-based resampling.
However it is not proof of better end-to-end clustering because the original
singleton-cluster fraction also rises from 96.99% to **97.9191%**. Splitting
more aggressively can improve merge precision while worsening story
fragmentation. Global reference-story fragmentation remains unmeasured.## Concrete remaining clustering defect

D-098 inspected the final URL-stratum DIFFERENT sample. Fourteen of the sixteen
false URL pairs share one or more `bsky.app/hashtag/...` navigation URLs.
Those source-internal hashtag pages are currently treated as specific canonical
URL anchors because the broad-URL guard recognizes tag/topic paths but not the
Bluesky `hashtag` path.

Other false merges include recurring live/stream endpoints reused for different
items. These are cheap-normalization defects, not evidence that an LLM is needed.

Next repair should explicitly classify source-internal hashtag/navigation URLs
and recurring live/index surfaces as non-decisive. That repair must be declared
before a new blind development sample; D-098 does not change code or rescore the
current labels.

More importantly, do not continue optimizing within-cluster precision alone.
The next cluster assessment must include independently enumerated reference
stories so merge precision and story fragmentation/recall are measured together.

## Source coverage interpretation

D-097 reports primary connected-wall coverage 97.4758%, below the unchanged 99%
proposal. D-098 reconstructs the non-connected time from the attempts log:
- initial handshake: about 1.268 s;
- three intentionally forced reconnect gaps: about 3.987 s total.

These explain essentially all primary downtime. The continuous shadow, with no
forced reconnect, records **99.3858%** connected-wall coverage.
Therefore the 97.48% stress lane must not be interpreted as ordinary source
availability. Before freeze, keep the 99% standard but separate:
1. steady-state connected coverage, measured on a sufficiently long lane without
   artificial reconnects; and
2. forced-resume correctness, measured by deterministic redelivery/catch-up and
   differential-loss checks.

This is metric clarification, not a lowered gate. Upstream completeness remains
UNKNOWN regardless of either local metric.

## Reference-design review

D-097's strongest reference concepts are accepted for further development:
- contestant-independent enumeration;
- preserve single-source/no-link material;
- semantic `reference_story_id` independent of predicted clusters;
- first local causal ROUTE time;
- fixed residual discovery and pre-output waste samples;
- no all-stream recall claim from a bounded beat.

But the proposed primary membership rule
`author DID in issuer roster OR links an issuer root domain`
is not yet a valid corporate-disclosure reference surface.

The label-free ten-domain probe has 28 exact-deduplicated matches in 35 minutes:
27 are `amazon.com`, from four authors. D-098 qualitatively spot-checked ten of
those raw cards; all ten are affiliate/product promotion rather than Amazon
corporate disclosure. Root-domain membership therefore mixes arbitrary
third-party commerce/spam into the supposed issuer-disclosure denominator.
The same probe only scans literal URLs in post text. It does not establish
facets/embed URL volume, issuer DIDs, no-link cards or revisions. Its 1,152/day
projection is therefore a warning/lower-bound scenario, not the workload of a
complete reference universe.

Before labels, split the candidate reference surface:
- **primary issuer-owned lane:** verified/predeclared official issuer DIDs and
  optionally vetted issuer-owned IR/news endpoints;
- **third-party domain-link lane:** residual/discovery diagnostic unless a
  separate deterministic inclusion rule is justified.

Do not blindly union arbitrary root-domain links into the complete positive
reference frame.

## Strategic S10 implication

D-097 is useful progress, but another all-stream pair-precision-only tuning cycle
would risk overfitting toward singleton clusters and spending effort on irrelevant
Bluesky bot/navigation categories.

The next bounded S10 block should first make the business/reference surface real,
then perform one declared cluster repair and evaluate the two together.

Recommended order:
1. build a metadata-only official issuer DID/owned-domain manifest under a
   deterministic public-list policy;
2. measure primary-lane cards, no-link cards, revisions and third-party residual
   volume without labels;
3. run a longer canonical steady-state lane for the 99% availability test while
   keeping the already-proven forced-resume test separate;
4. predeclare the low-risk URL/navigation repair, including
   `bsky.app/hashtag/*` and recurring live/index surfaces;
5. on a **new development interval**, create the scoped independent story
   reference and measure both cluster precision and reference-story
   fragmentation/coverage;
6. measure actual two-pass/adjudication workload and whether >=30 unique ROUTE
   stories is plausible;
7. only then choose the fixed dev/locked duration and request freeze-readiness
   review.

If the scoped cluster still cannot approach the 0.90 precision proposal without
unacceptable fragmentation, redesign or stop the cluster path rather than
relaxing the gate.

## Exact next action

Remain **S10 / LAB_READY / UNFROZEN**.

Run one separately declared S10 reference-volume + joint-cluster-quality block
as described above. Do not implement/tune Code or Fly, acquire locked data,
freeze 6h+24h+24h, lower the 0.90 gate, broaden to more sources, use paid
embedding/LLM preprocessing, or retune A5.
