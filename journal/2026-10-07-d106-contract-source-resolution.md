# D-106 — Bounded contract/source-resolution research

Date: 2026-10-07, Asia/Bangkok. Base commit:
`bf3a1fdd8ab34a47726924226f311c0e12f90070`.
State before/after: LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99 unchanged.

## Intent and startup

Owner authorized official/current key/history contract research, at most two
alternate candidate families if Jetstream failed, then a decision matrix,
journal/checkpoint and commit/push for independent Rex/GPT review. Repository
truth takes precedence over the handoff. The projectless chat cwd initially
contained work/ and outputs/ only. Ran the exact TopTeam fallback bootstrap,
cloned Dreamfinal/LabFlyBain into work/LabFlyBain, then ran the fallback again from
that active checkout. Its external workspace/memory is authoritative for this
checkout. No TopTeam runtime/control files were added to the repository.

Read AGENTS and current_state first, then ROADMAP/state machine/charter/DECISIONS,
HANDOFF_PROTOCOL and referenced D101-D105 reports, plans/JSON, journals and
checkpoints plus Protocol V1 draft. A read-only investigator read the full
cumulative DECISIONS and corroborated constraints. Startup receipt pins all
read files at the base. HEAD/main, fetched origin/main and remote main were
bf3a1fd; fresh checkout clean. No canonical Staff transition was requested.
Primary execution was structured web plus terminal/files; Serena/RDC were not
exposed in this session. Historical original external datasets were not replayed.

## Research performed

Resolved official provider repository HEADs with gh api commits/HEAD, retained
immutable raw source by SHA, inspected current official documentation and the
published account-page bundle. Key generation mechanics are documented OAuth
account UI/label/expiry/one-time secret. Service-level free claim is published.
Numeric byte allowance/refill rate and explicit payment/trial/credit exclusions
remain UNKNOWN; no authentication or account/key mutation was performed.

Latest-version retention and compaction physically removing superseded payloads
remain explicit at current Jetstream HEAD8facdb4. Reviewed plan/list/segment/block
lexicons and segment/block handlers expose current generation access, with no
consumer old-generation selector or full pre-compaction-history guarantee.
Result: INCOMPATIBLE with D102 exact strict-prefix48h historical replay. No hosted
archive requests or download attempts followed; D104401 remains authentication
evidence only. No empirical payload-loss/watermark claim is made.

Surveyed exactly two alternate candidate families: GH Archive direct raw hourly
files and HN Firebase/Algolia HN Search. Selection was based on published archive
or historical date-query capabilities and community/source format, before labels.
GH Archive has real event payload archives but no adequate per-event observation
clock/original-order/retained-version contract. HN is mutable current items/search
with creation-date lookup, not a full mutation event history. Both fail D102's
mandatory contract gate. No hourly event file, item/search payload or other
semantic dataset was requested. Other incidental search hits were not pursued.

Recommendation only: owner/Rex consider a separately predeclared prospective
append-only first-observed capture on the existing live source. Minimum wait48h
after a future declared start plus setup/sealing/QA. Local captured-prefix
integrity and provider-global completeness are separate claims. Scope/clock/gap/
durability plan requires an explicit owner decision; no capture has started and
D102/D103 strategy/plan/draft JSON are unchanged.

## Reproducible evidence and limits

External artifacts: catalog external_root under LabFlyBain-dceb374736/artifacts/
lab002-d106-contract-research/. Retain all24 public doc/source bodies with exact
URL/hash/size. Root12alternate GETs have declaration,20s request timeout,2MiB cap,
zero retries, request clocks/headers/status. Investigator12Jetstream captures have
original manifest/body hashes and capture date; per-request response metadata is
not retained. This limitation does not convert UI/source inspection into an
operational free entitlement. Online dynamic docs may change; offline originals
and immutable raw source are the reproducibility evidence.

Root research commands include gh repo clone, gh api repos/{provider}/commits/HEAD,
provider tree inspection, official web page/search reads, and the external
root fetch_d106_alternatives.py document-only capture script. No credentials were
used for provider docs; existing GitHub account authentication used for repo/gh
metadata only. No secret values were inspected or saved. Source GETs are research
documents/code, not event retrieval or acquisition experiments.

Added D106 report, this journal, source catalog, decision matrix and checkpoint;
appended D106 DECISIONS and updated current_state pointers/next action. Added
exact-byte .gitattributes entries for D106 evidence. No runtime/tests/requirements,
historical experiment evidence, protocols, contestants, labels, thresholds or A5
files changed. Fresh clone has none of the earlier sessions' unrelated untracked
files; no claim is made that they were independently inspected or recovered.

## Completion and handoff

State-appropriate checks: JSON parsing, source-body/catalog hash/size verification,
checkpoint final pins, relative links, DECISIONS append-only, exact permitted
diff scope, unchanged runtime/protocol/A5 and git diff --check. No radar regression
test was needed for this documentation-only change, and no old89-test result is
reported as a fresh run. Internal independent review checks evidence/inferences
only; it is not Rex/GPT approval or a strategy authorization.

Internal review accepted the final documents after root clarified the published
live no-key/no-metering statement separately from archive-key entitlement and
prospective operational validation NOT_RUN, and replaced a dangling D101 source
ID with an exact repository path/base/SHA256 reference. The reviewer rechecked
that reference and final cost/causal wording; no material finding remains.
Its initial unsupported-unmetered concern was corrected by the explicit official
replay statement. Original review and resolution are retained externally.

Next: independent Rex/GPT and owner review of D106 matrix and unresolved key
terms; explicit strategy decision before any acquisition. All D106 prohibited
actions remain NOT_RUN. This journal does not preclaim commit/push. Actual remote
SHA verification is recorded in external memory after Git confirms success.
