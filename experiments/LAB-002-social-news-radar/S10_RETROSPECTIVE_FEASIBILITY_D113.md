# D-113 — Retrospective evidence feasibility and screening Protocol V0 proposal

Date: 2026-10-09, Asia/Bangkok
Base commit: `9b6caf3bf2ea2722bf5638ee536d18950cf112eb`
State: **LAB-002 S10 / LAB_READY / UNFROZEN**; A5 remains **S99 archived**.
Recommendation: **NO_GO for starting the retrospective screening experiment.**

This is a bounded S10 feasibility result and an unfrozen protocol proposal. No
Code/Fly implementation, tuning, benchmark, semantic-label opening, protocol
freeze, S20 transition, prospective capture, access-control bypass, or A5 work
occurred. The D110/D111 24-author, 42-day acquisition is not revived as a
fallback.

## Decision

No currently inspected source qualifies simultaneously for a fresh natural
screening frame, an uncontaminated blind reference, reproducible provenance,
usable source rights, and a named Fly mechanism with project-compatible data
rights. The two external candidate products are plausible **C-grade static
triage candidates**, but neither passes all gates. The best candidate for a
future rights-cleared feasibility check is the 101,040-row anonymized Bluesky
firehose dataset on Hugging Face, pinned to repository revision `ba6a661`; it
is not recommended for experiment start. Its published CC-BY-4.0 label does
not establish rights in the underlying user posts, completeness, or neutral
collection/sampling. The larger Zenodo archive has stronger stated historical
coverage but no visible dataset license on its record, coarse timestamps,
privacy/deletion obligations, and a 22 GB footprint.

The existing D099/D100 Bluesky tapes are the only sources here with witnessed
local receive clocks and A-grade causal-prefix potential. They are not a fresh
blind set: both were previously semantically judged/reviewed, their frozen
primary Microsoft/Netflix author lane yielded **zero primary cards and zero
primary ROUTE stories**, and broad residual traffic was only sampled/judged in
small, nonrepresentative subsets. D100's 101,583 raw events do not imply useful
news supply. The prior judgments may inform development/history only and must
not be repackaged as a locked evaluation.

Therefore: **do not start S20 and do not acquire the 22 GB archive.** Preserve
the small C-grade option as a future owner/legal review item only. If the owner
accepts those rights/provenance limits and selects a source, first return to
S10 for independent Rex/GPT review and a separately approved freeze decision.
If not, stop this backtest path. No default 42-day capture is proposed.

## Existing evidence audit

| Evidence | Provenance and measured volume | Clock/history grade | Completeness, fields, rights | D113 fitness |
|---|---|---|---|---|
| D099 raw tape | Bluesky Jetstream v2 `subscribe`; 107,867 frames, 102,607 create / 33 update / 4,668 delete / 559 non-post or unrecognized commit rows; 41,446 observed DIDs. Raw frames 76,139,862 B, envelopes 60,647,609 B. | **A for the bounded local observed prefix**: every envelope has UTC and monotonic receive clocks, contiguous local sequence and nondecreasing receive clock; provider cursor/order also retained. This is not a provider-completeness claim. | 1,200.325 s wall, 1,188.005 s connected, 98.9736% full-wall connected; upstream completeness UNKNOWN; file handles flushed but no fsync/crash-durability guarantee. Records can omit `record`, `text`, `langs`, `reply`, `facets`, `labels`, `tags`, or `embed`; deletes have no current record. 8/28 original provenance-response bodies were lost. Public stream terms did not establish commercial redistribution rights. | **Development only.** The 2-DID primary lane was empty. The residual population is not a predeclared natural blind frame; labels and derived references were already opened. |
| D100 raw tape | Same endpoint/collections; 101,583 frames, 97,572 create / 19 update / 3,397 delete / 595 non-post or unrecognized commit rows; 38,271 observed DIDs. Raw frames 71,939,798 B, envelopes 57,165,783 B. | **A for bounded local observed prefix**, with UTC/monotonic receive clocks and contiguous local sequence. `createdAt` is not a receive clock; observed anomalies range from about 347 days before to 2.2 days after provider time. | 1,200.252 s wall, 1,198.118 s connected, 99.8222% full-wall connected; upstream completeness UNKNOWN; no fsync/crash-durability guarantee. 28/28 D100 prelaunch metadata body pins verified in the historical review; this does not repair D099's eight lost originals. Post records have missing fields and mutable versions/deletions. | **Development only.** D101 verified zero primary cards / zero primary ROUTE stories among 28,757 English cards. Existing residual labels were a small review sample, not a supply estimate. |
| D108 capture | Public Bluesky AppView author feed for Reuters DID, 4 HTTP 200 requests, 8 observations, 20 distinct item IDs, 22 acquired presentations, one mechanically generated local ROUTE. | **B**: request/response order and local receive clocks retained; inter-request coverage gaps and provider-wide completeness unknown. Not a continuous first-seen tape. | 53,704 response bytes, 60,102-byte tape; one narrow publisher author; nonempty reply extraction, sustained availability, commercial republication rights, and mixed-source scope unproved. No auth, paid access, or bypass. | **Development mechanics background only**, not a quality/reference set or natural social-news sample. |

Record inventory inspected only structural fields and receipt metadata. No hidden
semantic labels, adjudication packets, blind packets, hidden maps, prediction
outputs, or prior score files were opened during D113. The historical D101
review findings are cited as prior repository evidence, not newly recomputed
labels.

## External candidate screen (cap: two)

| Candidate | Access and provenance evidence | Potential natural sample | Grade / rights and leakage | Verdict |
|---|---|---|---|---|
| `lukeslp/bsky-firehose-anonymized-dec-2025` at Hugging Face, revision `ba6a661` | Public dataset page; 101,040 rows; stated collection via Bluesky Jetstream, Dec 2–25 2025; 43,998 unique anonymized authors. Card gives fields and deletion-request contact. File is 29.1 MB. | A time-stratified sample of 500–2,000 posts is numerically plausible if the published count/range hold. However collection filters, inclusion probability, completeness, stable retrieval receipt/hash at D113, and sample neutrality are not established. No natural ROUTE rate can be inferred from row count. | **C** (post snapshot with no per-row locally witnessed first-observed history). Dataset page says CC-BY-4.0, but source posts remain Bluesky user content and the uploader's license does not by itself prove authority to license every post. D113 did not establish permission for this business research use or a deletion propagation SLA. Ingestion `timestamp` is not a witnessed local receive clock. Precomputed sentiment is forbidden input. | Closest candidate, **not GO**: rights, underlying provenance/completeness, and natural-sampling contract need independent clearance. No download or label inspection. |
| Failla & Rossetti, “Bluesky Social Dataset,” Zenodo v3, DOI `10.5281/zenodo.14669616` | Public Zenodo record; 22.0 GB total; records 235M posts / >4M users / stated 81% of registered accounts; end-of-April-2024 snapshot of history visible by then; individual object files listed. Access is direct and $0; no data download made. | The scale is ample for drawing 500–2,000 rows, but the population is a historical snapshot of accounts with posts before 2024-03-21, not a current or neutral newsroom audience. Timestamps are explicitly coarsened; item-level schema/coverage was not validated locally. | **C**; no event-level acquisition clock/order or revision history. Zenodo record's License field is blank. Dataset page documents opt-out/removal requests and pseudonymized/coarsened fields; requester and research-purpose context matter. Mutable interactions/likes and any user-outcome fields cannot be contestant inputs. | **NO_GO** under current rights, temporal, and cost-to-qualify uncertainty; 22 GB is unnecessary for this feasibility question. |

No source was downloaded and no provider access controls were bypassed. The
published URLs establish public metadata/access surfaces, not a complete data
license or independent confirmation of author claims. D106's GH Archive and
Hacker News candidates are historical context and were not counted as new
D113 candidate inspections.

## Field-level future-leakage mask

This mask is mandatory for any C-grade snapshot review. It applies symmetrically
to Code and Fly. “Allowed” means allowed only for the indicated limited purpose;
it does not turn snapshot time into an availability clock.

| Field / family | Stage-1 V0 handling | Reason |
|---|---|---|
| Raw post `text` as present in the pinned snapshot | **Allowed identically** as the only semantic contestant evidence. No hydration, external-page fetch, LLM, embedding, translation, or answer-like score before ROUTE. | It is the captured post body; C-grade claims remain static-only. |
| `createdAt` / `created_at` | **Mask from contestants**; may define predeclared sampling windows and display audit metadata only. | Author-supplied post time is not first-observed time; D099/D100 demonstrate extreme skew. |
| `timestamp` / ingestion, capture, file-created, provider time/cursor | **Mask from C-grade contestants**; selection/audit only where retained. A/B tapes may expose only sealed local causal receive order after a separate protocol defines it. | Provider timestamps/cursors and third-party ingestion time are not this experiment's witnessed availability clock. |
| Likes, repost counts, reply counts, views, scores, ranks, followers, engagement totals, bookmarks | **Mask all**, including any snapshot-time values. | Mutable engagement is future-sensitive and unfair across time. |
| Replies, quote/repost bodies, thread parents/roots, descendants, hydrated thread context | **Mask from contestants**; preserve IDs only in an isolated leakage-audit/reference layer if lawful. | Later context and interaction may reveal event outcome or duplicate reference. |
| Edits/revisions, latest-record state, deletions/tombstones, moderation labels, later availability/removal state | **Never expose later versions/status**. If no original version can be established, use only the exact pinned current body as static text or reject the row under the frozen rule. | Mutable history cannot be backdated. |
| External links, fetched page content, previews, cards, quotes from linked pages | **Mask**; do not dereference before ROUTE. A URL literal inside `text` stays as authored text only if the pinned item includes it. | Hydration could inject later evidence or source material. |
| Precomputed sentiment, emotion, topic, language, toxicity, quality, newsworthiness, embeddings, model scores | **Mask all**. Recompute only nonsemantic transport features if later frozen and identical for both contestants. | Derived annotations can leak semantic judgment or introduce a hidden model. |
| Author DID/hash, profile, avatar, bio, follower count, source reputation | **Mask from contestant decision inputs**; stable IDs may be used in isolated split/leakage grouping when permitted. | Prevent author/source identity shortcuts and train/blind leakage. |
| URI/post ID hashes, reply/thread hashes | **Mask from contestants**; isolated deterministic dedup/split audit only. | Prevent memorization and reference-ID leakage. |
| `langs`, language-detector output, hashtags, mentions, links, image/video flags, embed type, text/word/character counts | **Mask provided derived fields** for V0. The only permitted shared preprocessing later must be predeclared and content-derived from the same visible text. | Third-party preprocessing and extracted metadata are not required to establish the minimal static question. |
| External reference articles, market/price outcomes, earnings results, later corrections, hidden human labels/story IDs, judge notes, contestant outputs | **Hidden from contestants; reference layer only.** | Direct label/outcome leakage. |

### Exact retained/external fields

| Source field | V0 disposition |
|---|---|
| HF `text` | Allowed as exact pinned post text only. |
| HF `author_did_hash`, `uri_hash` | Split/dedup audit only; mask from contestants. |
| HF `reply_parent_hash`, `reply_root_hash` | Split/leakage audit only; mask from contestants as reply/thread context. |
| HF `sentiment`, `sentiment_score` | Mask; precomputed semantic outputs. |
| HF `created_at`, `timestamp` | Frame audit only; mask from contestants; neither is a local witnessed receive clock. |
| HF `language`, `char_count`, `word_count`, `has_images`, `has_video`, `has_link`, `embed_type`, `hashtags`, `mentions`, `links` | Mask the supplied derived/extracted fields. Never fetch links/media. A later frozen shared transform may derive nonsemantic fields from the same text only. |
| D099/D100 frame `did`, `cursor`, `time_us`, `kind`, `commit.operation`, `commit.collection`, `commit.rev`, `commit.rkey`, `commit.cid` | Mask from any C-grade contestant input. IDs, event kind, revision and operation are audit/split/dedup only. For a separately authorized A-grade replay, local event order may be used only from the witnessed receipt sequence and never backdated to `time_us` or `createdAt`; D099/D100 are still development-only. |
| D099/D100 `commit.record.$type` | Schema/eligibility check only; not a predictive input. |
| D099/D100 `commit.record.text` | Exact text at that received event only; all later revisions remain unavailable to earlier prefixes. Here, development/background only. |
| D099/D100 `commit.record.createdAt` | Mask; it is not first-observed time and is demonstrably skewed. |
| D099/D100 `commit.record.langs`, `facets`, `labels`, `tags` | Mask all supplied metadata/annotations. |
| D099/D100 `commit.record.reply` | Mask parent/root/thread references and any future context; isolated leakage audit only if needed. |
| D099/D100 `commit.record.embed` including external `description`, `title`, `uri`, thumbnail/ref/mime/size or record embeds | Mask all embed/context fields; do not hydrate or dereference. |
| D099/D100 `received_at_utc`, `received_monotonic_ns`, `local_seq` | For Grade A only, sealed evaluator timeline/audit fields; not static C-grade inputs. They do not repair blind contamination. |
| D099/D100 envelope `schema_version`, `frame_path`, `frame_offset`, `frame_length`, `frame_sha256`, `previous_frame_sha256` | Integrity/audit only; mask from contestants. |
| D099/D100 envelope `cursor`, `time_us`, `rev`, `operation`, `collection`, `cid` | Integrity/event-type audit only for this proposal; mask from C-grade contestants. A separate A-grade protocol would have to declare any event-order use in advance. |
| D099/D100 attempt `attempt`, `at_utc`, `at_monotonic_ns`, `event`, `cursor`, `previous_cursor`, `previous_time_us`, `resume_field`, `uri` | Acquisition/gap provenance only; mask from contestants and retain in source audit. |
| D108 response/tape `request`, response headers/body, `createdAt`, `indexedAt`, reply/thread, engagement, author, embed, route/action and observation clocks | Mechanics/provenance only; no contestant or quality use. If a future static D108-like sample were proposed, only exact item text could be evaluated after rights/schema review; no time/route claim. |
| Zenodo v3 fields | Item-level schema was not validated. **Mask every field** until a row-level schema and rights audit proves a field is original post text; then only exact text could be a candidate input. All time, interaction, identity, feed outputs, scores and derived fields remain masked. |

For A/B contemporaneous tapes, each `create`/`update`/`delete` is a new
first-observed event only at its recorded local receive clock. A past `createdAt`
does not backdate availability; later revisions/replies/deletes are not visible
to earlier prefixes. This carve-out does not make D099/D100 blind or authorize
their reuse as locked data.

## Screening-specific Protocol V0 (proposal; not frozen)

**Question.** On one reproducibly pinned, lawful C-grade static snapshot, does a
named Fly mechanism select a more useful set of post presentations than a strong
sparse/statistical Code baseline at the same fixed ROUTE budget and total
resource accounting? This cannot test first-observed discovery, 15-minute
detection, causal temporal advantage, or browser navigation.

**Frame selection before labels.** Select one source only after source-owner
rights/access review. Pin source/version and hashes, schema, collection
statement, row count and date bounds. Select one whole fixed date window using
metadata alone, then use a published deterministic seed to sample all eligible
rows uniformly within that window. Deduplicate exact repeated post IDs before
sampling. Do not choose windows, authors, keywords, or rows from content quality,
engagement, external outcomes, or labels. Candidate size is **500–2,000
presentations if naturally available**, a starting range, never a quota. If
fewer are available or rights/coverage fail, stop; do not replace the window.

**Development/blind isolation.** Freeze the source and deterministic date
windows before any new semantic labels. Allocate non-overlapping early DEV and
later BLIND windows with a predeclared 7-day embargo; use author-hash and
thread-root groups only in the isolated split builder. Independent reference
judges assign story-family IDs, including singleton stories, without seeing
split role or contestant outputs. Before any contestant run, a deterministic
rule moves an entire cross-window story family to BLIND and removes it from DEV;
the split receipt reports all purges. Never train or tune on BLIND. If source
metadata cannot support a deterministic split or story-family leakage audit,
reject the source. Previously opened D099/D100/D108 material is DEV/background
only and never becomes BLIND.

**Reference.** Two independent human reviewers label every sampled presentation
for definite ROUTE / definite SKIP / UNCERTAIN and independently record event
identity, including single-source stories. Judges see only the exact pinned
snapshot item plus a predeclared bounded reference packet limited to material
published on or before that item's fixed snapshot cutoff; no later market
outcomes, later corrections, contestant output, or hidden split indicator.
Adjudicate disagreements under a written rubric.
Report full counts, disagreement, UNCERTAIN-as-bounds sensitivity, singleton
count, distinct definite ROUTE story count, and workload. Do not force a
consensus or erase uncertain/single-source cases. ROUTE-supply prevalence is
currently **unknown**; do not infer it from raw event volume or source card
counts.

**Contestants and fairness.** Stage 1 is **SKIP / ROUTE only**. Both receive
the same normalized visible post text, same deterministic row order, same
missingness, same DEV rows and same maximum of 35% ROUTE opportunities per
predeclared block. Report Route-All and the quota-only gross reduction so a
35% cap is not mistaken for learned discrimination. No browser navigation or
LLM call occurs. No labels, content selection, outcome or engagement feature
enters a contestant.

- Strong Code candidate: regularized sparse logistic/linear selector over
  predeclared lexical word/character n-grams with DEV-only TF-IDF/term-frequency
  statistics and a fixed threshold candidate grid; no semantic embeddings,
  pretrained model, author prior, or temporal/change feature. Calibrate only
  on DEV with the declared finite search count.
- Fly candidate: connectome-derived **whole-brain LIF circuit based on the
  repository's FlyWire FAFB v783 / Shiu et al. (2024) provenance**, with a
  deterministic sparse feature-to-sensory-unit transduction and a fixed firing
  threshold for ROUTE. Reset network state for each independent post; do not
  carry habituation across an arbitrary snapshot order or claim temporal
  advantage. This mechanism is a proposal, not implemented or tuned. It has no
  established news-text sensory map, and FlyWire data are documented locally
  as CC BY-NC-SA 4.0; rights for this commercial project must be cleared before
  use. Do not retune or borrow A5 parameters.
- Equal allowed input, route ceiling, DEV information, candidate/evaluation
  count, compute hardware, wall-time measurement, and downstream payload/token
  accounting. Record per-contestant CPU, peak RAM, wall time, gross route
  attempts, deduplicated dispatches, and input tokens. Any downstream token
  estimate uses one pinned tokenizer/payload and is workload accounting only.

**Directional analysis and stop.** Compare story recall and number of distinct
definite ROUTE stories against gross routes and net dispatch at matched budget;
include uncertainty intervals and adverse UNCERTAIN bounds. Small positive
denominators remain directional only. A promising screen requires Fly to show
a visible non-dominated point versus strong Code at equal ROUTE budget without
material resource regression; this is not a win or statistical confirmation.
If Code dominates, stop the static Fly path. A C-grade static loss cannot reject
Fly's separate temporal/browser hypothesis. If fewer than 20 distinct definite
ROUTE stories occur naturally in the entire 500–2,000 row frame, or the blind
denominator is too small/uncertain, report INCONCLUSIVE and stop without
window replacement, sample enrichment, or confirmatory claims.

## GO/NO_GO and freeze-readiness checklist

**D113 verdict: NO_GO for experimental start; Protocol V0 remains a proposal.**
No source clears all mandatory source gates, and the Fly source/license and
text-to-circuit transduction are unresolved. The nearest source candidate is
the Hugging Face 101,040-row dataset, conditional on written rights and
collection-provenance review; its published volume cannot establish usable
natural ROUTE supply. A legal/source review must also resolve whether a
commercial research project may retain/process the source text and honor
deletion requests.

Before any later S10 freeze request, independent Rex/GPT and owner must check:

1. Written source license/terms, lawful $0 acquisition route, retention/deletion
   handling, source provenance, snapshot hash/version, complete field schema,
   and explicit scope of allowed internal use.
2. Demonstrated deterministic natural frame and row-level completeness/missing
   field report; no content/outcome-conditioned selection.
3. Pre-label DEV/BLIND windows, author/thread isolation, story-family purge
   rule, exact leakage masks, and proof that old D099/D100/D108 labels stay out
   of BLIND.
4. Human-reference rubric, reviewer capacity and cost approval. Planning
   arithmetic only: at 30–60 sec per item per reviewer, two independent passes
   across 500–2,000 items imply about **8.3–66.7 judge-hours**, before grouping,
   research, breaks and adjudication. A 25–50% reserve raises the rough total
   to **10.4–100 judge-hours**. This is not measured workload; measure a
   separately authorized neutral timing pilot before freeze.
5. Natural ROUTE supply uncertainty measured only through the authorized blind
   reference, with uncertainty and stop rule; no extrapolation from raw rows.
6. Strong Code feature schema and fixed search budget, Fly circuit/transduction
   provenance and commercial-use rights, exact code/data/runtime pins, equal
   budgets and resource accounting.
7. Independent review accepts the proposal; owner separately authorizes a
   protocol freeze. Only then may sequential S20 preparation be considered.

If these conditions cannot be cleared for a source without relying on
unsupported rights or biased selection, stop LAB-002's retrospective POC. Do
not substitute a 42-day capture by default.

## External evidence references (checked 2026-10-09)

- Hugging Face dataset page and its stated size/license/source: [anonymized Dec-2025 Bluesky firehose dataset](https://huggingface.co/datasets/lukeslp/bsky-firehose-anonymized-dec-2025/tree/main); [dataset README](https://huggingface.co/datasets/lukeslp/bsky-firehose-anonymized-dec-2025/blob/main/README.md); [data dictionary](https://huggingface.co/datasets/lukeslp/bsky-firehose-anonymized-dec-2025/blob/main/data_dictionary.json).
- Zenodo v3 dataset description, time coarsening, opt-out and files: [Bluesky Social Dataset, DOI 10.5281/zenodo.14669616](https://zenodo.org/records/14669616).
- FlyWire source/license and model provenance are documented in the repository's local `artifacts/local/flywire-v783-reference/README.md`, `DATA_SOURCES.md`, and `data/metadata/build_manifest.json`; local source says FlyWire FAFB v783 is CC BY-NC-SA 4.0 and cites Shiu et al. 2024.

## Read next

- Machine-readable source/evidence inventory: `manifests/d113-retrospective-feasibility/evidence.json`
- Screening Protocol V0: `S10_SCREENING_PROTOCOL_V0_D113.md`
- Journal: `journal/2026-10-09-d113-retrospective-feasibility.md`
- Checkpoint pins: `manifests/d113-retrospective-feasibility/checkpoint.json`
