# D-099 — fixed reference-volume and joint-quality development block

LAB-002 remains **S10 / LAB_READY / UNFROZEN**. This block completes the
declared development procedure, but does not establish joint issuer-story
quality or freeze readiness. A5 remains archived at S99.

## Results and disposition

| Measure | Fresh D099 result | Meaning |
|---|---:|---|
| Source events | 107,867 | Complete fixed 1,200-second acquisition; first 120 seconds excluded from quality |
| Steady-state connected fraction, full wall | 98.9736365906% | FAIL unchanged >=99% proposal |
| Acquisition-wall connected fraction | 98.9997757647% | Also below 99%; excludes post-acquisition pin overhead only |
| Primary issuer English cards | 0 | Complete observed DID lane is empty |
| Primary unique adjudicated ROUTE stories | 0 | Coverage/fragmentation denominator empty; null |
| Third-party issuer-domain cards | 43 | Residual only; no primary membership |
| Residual reviewed | 24 | 12 domain-link + 12 other English cards |
| Global create pair precision | 10.5294032445% | FAIL; diagnostic outside issuer story denominator |
| Extreme all-UNCERTAIN-as-SAME precision | 72.4152665122% | Still below 90%; sensitivity point estimate, not a confidence bound |
| Original singleton-cluster fraction | 98.11273038% | Descriptive full 1,200-second replay; different scope from scored pair interval |
| Primary create pair precision | null | No primary pair population |
| Primary-owned waste units | 0 | Empty frame; no radar waste claim |
| >=30 unique ROUTE story plausibility | NOT ESTABLISHED | No locked duration may be frozen from this interval |

Full pair-stratum counts/populations, residual labels and judging metrics are
in `manifests/d099-reference-quality/joint-result.json`. Singleton and cluster
counts are in `clustering-summary.json`; they are descriptive, not evidence
that stories are preserved. Full mixed-cluster purity and all-stream recall
remain unmeasured. A higher pair precision cannot substitute for joint quality.
Proposals remain merge precision >=0.90, primary story fragmentation <=0.20
and steady-state connected coverage >=0.99. Empty primary false-merge count
does not establish absence of false merges.
The pair sample has {'SAME': 16, 'DIFFERENT': 23, 'UNCERTAIN': 57}; 57/96 UNCERTAIN and
71/96 pair disagreements expose substantial judgment instability. These
internal labels are insufficient for validated business-quality claims. The two
residual ROUTE cards are outside the primary universe and cannot support issuer
story-supply or locked-duration decisions.

## Source contract

Canonical `wss://jetstream.us-east.bsky.network/subscribe`, post/repost collections,
provider cursor for resume/order and `received_monotonic_ns` for decisions.
No scheduled reconnect occurred. One spontaneous connection failure occurred;
two attempts, one inclusive cursor overlap/redelivery, one exact duplicate
removed by Fold. Initial handshake is 1.2913169s;
connected time 1188.0052944s over full wall
1200.3249909s. Availability uses monotonic durations,
not subtraction of UTC timestamps. Do not round the acquisition result up to
99%. Forced-resume correctness remains separate accepted D097/D098 evidence.

Raw frame/envelope hashes, offsets, sequence, previous-frame chain, cursors,
local receive ordering and high-water were checked. Python handles are flushed;
there is **no fsync/crash durability guarantee**. Upstream completeness is UNKNOWN.
See `source-validation.json` and the pinned external raw archive.

## Issuer scope and provenance limitation

The fixed D097 ten-domain candidate list yields two eligible exact corporate
root-domain Bluesky handles: Microsoft and Netflix. Metadata-only public proof
uses handle resolution, DID reverse alias, DNS ownership binding and corporate
root/profile metadata. Deterministic hash ranking selects both without feed or
label inspection. Unverified candidates are excluded by this strict contract;
this is not proof that they lack other official accounts. No source expansion.

All enumeration uses the immutable pre-capture issuer-manifest hash
`8ad1ca5bc4b7cf8327df9d7d6b482857df3efa629ac71e6fe8a905ee10b3b1c4`.
The roster/DIDs/ranks/check outcomes never changed. Primary membership is author
DID only; arbitrary domain links remain residual. English content creates and
changed revisions would be reviewed completely, including no-link posts.
Literal/facet/embed URLs are extracted; shortened links are not hydrated.
Native quotes/reposts use only version-matched, previously observed context.

**Evidence-retention defect:** an accidental metadata refresh overwrote eight
of 28 original prelaunch response bodies. Twenty exact original body hashes
remain; the eight originals were not recoverable in the external workspace.
Original DNS and corporate-root bytes for both selected issuers are among the
lost bodies. The sealed manifest retains parsed DNS/check results, and exact
original handle-resolution, DID-document and profile bytes remain for both.
Replacement responses support the same bindings but are explicitly later bytes;
they do not repair the missing original evidence. This limits provenance audit
reproducibility. The collector now refuses a nonempty response directory before
network access. `provenance-retention.json` records every affected body.

## Label-free volume and practical workload

The scored 1,080-second interval has 29,618 distinct declared-English cards;
43 third-party issuer-domain cards and 29,575 other English cards. The primary
lane has zero operations/cards/revisions/no-link/link/native-related observations
in this window. Missing count keys in the sparse receipt mean zero observations,
not a positive complete-source claim. Warmup primary context is also empty.

Daily linear scenarios: primary 0 observed cards/day and domain residual 3,440
cards/day. Neither is an expected workload estimate: the short single time-of-day sample,
two selected accounts, language scope and UNKNOWN upstream completeness prevent
that inference. The cap check says the empty frame fits; it cannot establish
that a useful locked reference is practical. A label-free historical D095 raw
probe with the same sealed roster likewise found zero primary cards in 35
minutes and 77 domain residual cards. No D095/D097 labels or predictions scored
this repair. Two sparse observations do not establish >=30 story supply.

## Repair and fresh blind audit

Only predeclared structural navigation/hashtag/topic/search/profile/channel,
recurring live/stream/station and generic index URL surfaces became non-decisive.
Concrete Bluesky post URLs remain eligible; all URL metadata remains. Lexical,
clock, cursor and numeric thresholds were not changed. Final code and sampling
were sealed before labels; no tuning after fresh labels.

Fresh scored create pairs use 32 per exact/URL/other stratum with seed
`d099-pairs-v1`, census if smaller. Independent raw reference enumeration and
fixed residual/waste seeds precede all judging. Two new blind contexts saw only
causal cards/pairs/rubric. Semantic event identity adjudication used descriptors,
not predicted cluster IDs. No network, future hydration or contestant output.
These are internal same-model development judgments, not Rex/GPT freeze approval.

Each pass judged 120 units. Label disagreements:
{'cards': 1, 'pairs': 71, 'waste': 0}; rate 60.000000%.
All 24 residual card identities
were adjudicated, along with label disputes. Descriptor text differences are
syntactic; semantic grouping disagreement is separately reported with its
comparable-pair denominator. Actual pass/adjudication wall seconds:
[103.9061502, 240.5838298, 184.0027462]; summed automated wall
528.493s (concurrent passes overlap).
This includes file/tool overhead and is not human judge-hours.

## Verification and next action

89/89 social-radar tests PASS; independent pre-label review accepted the final
guards. Two fresh replay runs and two raw-reference/joint preparations reproduce
all ten content outputs byte-for-byte. Source-code seal and public artifact pins
are exact; raw/social text, maps, labels, scripts and response bodies remain in
the external TopTeam workspace, referenced by `external-catalog.json`.
Unrelated docs/translations/journal/third_party files are excluded from staging.

Request Rex/GPT independent review of D099's bounded evidence, null denominators,
provenance loss and S10 disposition. Do not request a freeze based on these
results. A subsequent separately predeclared label-free issuer supply study must
establish a useful bounded primary cohort/duration and >=30-story plausibility;
any ownership rule/cohort change must precede new labels and have fresh evidence.
A further separately declared non-forced availability observation must address
the unchanged 99% proposal. No Code/Fly, locked acquisition, S20, threshold
relaxation, paid service or A5 retuning is authorized.
