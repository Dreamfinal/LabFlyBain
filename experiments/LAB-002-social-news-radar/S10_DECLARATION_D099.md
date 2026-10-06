# D-099 — reference-volume and joint cluster-quality declaration

Declared 2026-10-07 before fresh acquisition or labels. Development only;
S10 / LAB_READY / UNFROZEN. Base D098 `35e144875467e9b36b41094b5a030213f73eda7b`.

## Scope and fixed procedure

Use the D097 ten-company metadata candidate list (Apple, Microsoft, Alphabet,
Amazon, NVIDIA, Tesla, Meta, Netflix, Intel, AMD). Resolve official Bluesky
accounts without reading feeds or posts. A corporate-domain handle must resolve
to a DID and the DID document must return that exact handle; independently
document corporate ownership of the domain. Record unavailable/unverified
candidates. Select at most three verified candidates by ascending
SHA256(`d099-issuer-v1\0` + canonical issuer domain), before capture and labels.
The manifest is a development candidate, not a representative issuer sample.

Primary reference membership is **author DID in that verified roster only**.
Corporate domain links from other authors are residual evidence. No off-platform
IR/news acquisition enters the social denominator. Record all primary post
operations; semantic review covers every distinct declared-English create or
content revision, including no-link cards and single accounts. Report missing
language/non-English exclusions and left-censored updates separately. Do not
silently treat the language-limited frame as all issuer content.

One new canonical post/repost Jetstream capture: 1,200 seconds, no scheduled
reconnect within that window (`reconnect_every=86400`), max 300,000 events and
1,000,000,000 archive bytes. First 120 seconds supply excluded causal context;
the remaining fixed 1,080 seconds are the reference/quality interval. Never
extend based on labels or observed activity. The bound is 5.7 times D097's
210 seconds and tests steady-state mechanics, not daily story sufficiency.
Provider cursor remains resume/order; received_monotonic_ns remains decision
clock; time_us remains metadata. Include startup handshake in availability.
Forced-resume correctness remains separately accepted D097 evidence. No fsync
or upstream completeness claim. Abort/early-bound captures cannot certify this
duration; retain and report them.

URL guard changes are separately declared in `url-repair-declaration.json`
externally before labels: source navigation/hashtag/profile/channel/topic/search,
recurring live/stream/station and generic index surfaces are non-decisive;
preserve URL metadata. No other threshold/text/lexical repair is authorized.
Pin final source/config before replay and labels. No tuning after fresh labels.

## Sampling and judging

Label-free enumeration reads verified raw envelopes, not predicted clusters.
Deduplicate exact operations with Fold, preserving distinct revisions. Compare
record bytes for same-content updates, retain them as volume metadata. Review
all scored primary English cards (cap 400; above cap means infeasible, no
post-label downsampling). Native reposts/quotes are counted separately; expose
target context only if its exact CID/version was locally observed earlier.
Literal/facet/embed URLs are extracted without resolving short links. Unresolved
short links remain unknown; no future hydration.

Warm-up primary English snapshots are supplied as causal context, excluded from
scored card/story counts; repeats without a new material fact are not new ROUTE.

Residual: fixed SHA256 seed `d099-residual-v1`, up to 12 third-party issuer-domain
cards and 12 other English cards, with exact frame sizes/inclusion probabilities.
No residual card enters primary unique-story denominator.

Merge precision: fresh create cards in the scored interval, 32 within-cluster
pairs per exact/URL/other stratum, seed `d099-pairs-v1`; census if smaller.
Report population-weighted conservative SAME precision with UNCERTAIN/missing as
failures, all three strata, unchanged >=0.90 proposal, and sample limits.
Also report primary-only fresh-create pair population and estimate if nonempty,
32 per stratum with seed `d099-primary-pairs-v1`. No
cross-retrieval sample may be reported as global fragmentation.

Waste: fixed seed `d099-waste-v1`, up to 12 primary shared cluster/5-minute
activity units selected before any contestant output, irrespective of account
count. A cluster enters the business frame when a primary original is observed;
subsequent create/revision/native-repost activity in that cluster creates units,
including native-only activity buckets. Ownership is causal, including warm-up.
End-of-unit snapshots use only observed primary versions at that time, capped
at the 10 most recent distinct primary records (draft payload section 9);
report omitted-member counts. Complete primary card review has no payload cap.
Other authors' activity never expands the issuer-card/story reference denominator.
No contestant runs, so this measures reference workload, not radar waste.

Two fresh independent blind contexts receive only causal cards/pairs and rubric;
no cluster IDs/reasons/scores, hidden membership, saved D095/D097 labels or
network. Each reference label includes a specific event descriptor. A separate
blind adjudication resolves label/identity differences. Identity is the hash
of a semantic event descriptor, never a predicted cluster ID. Time each actual
pass/adjudication, report operational and semantic disagreement separately.
Internal same-model review cannot approve freeze.

## Joint metrics and decision

For the complete scored primary reference, report unique adjudicated ROUTE story
IDs, earliest local ROUTE observation, represented stories, clusters per story,
fragmented stories / ROUTE stories (unchanged <=0.20 proposal), and false merges
among adjudicated primary stories. Missing cluster assignments count as
unrepresented; an empty ROUTE denominator yields null, never perfect recall.
Full mixed-cluster purity is established only where all needed members are
judged; do not infer purity from primary-only labels.

Report actual primary/residual/waste unit counts, judging wall time and
disagreement/adjudication, plus observed story rate. Daily linear projections
are scenarios with short-window/time-of-day limits. Zero or sparse stories do
not justify freezing a locked duration or predicting >=30 ROUTE stories.

Keep S10 regardless of this block. No Code/Fly/Code+Fly, locked acquisition,
Protocol V1 freeze, gate relaxation, paid service, embedding, LLM preprocessing,
source expansion, dashboard, A5 retuning or unrelated file edits.
