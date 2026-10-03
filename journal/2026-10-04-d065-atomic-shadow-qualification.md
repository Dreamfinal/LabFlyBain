# D-065 — Atomic shadow field binding and qualification evidence

## Intent and boundaries

2026-10-04 Asia/Bangkok. Continued from clean main `9d1f7fd5e55ec4e25faf130b7eab3514b32943fc`
and the repository's D-064 next action; TopTeam context helper resolved the same
external workspace with `repo_files_created: 0`. The owner relayed GPT's checkpoint
review and explicitly ordered shadow qualification before semantic consumers,
structured mechanism/verification before rendering, structural drop-one novelty,
and full replay only at coherent checkpoints.

S10 development on the existing 686 records. No contestant/ranking/candidate
semantic changes, cap tuning, matrix-runtime, Luna contestant, holdout, new data,
competition, native/API or automation work. The ≥2 distinct raw records / ≥2
distinct headlines gate and ≥687 usable-nonduplicate editorial goal are unchanged.
Shared EventGraph is only development scaffold; formal contest question remains
an owner decision. Raw headlines/IDs, large reviews and snapshots stay external.

## Fixed real-news sample before extractor edits

Added `atomic_probe_v4.py`: freeze a deterministic sample of distinct normalized
headlines with eight lexical inspection strata, preserving exact-copy record IDs.
Strata are not event labels and priority can put a market+forecast title in the
forecast bucket. Six slots per bucket were requested; operations contains only
four distinct titles under that priority, so actual sample is **46**, not 48.

External base: the canonical workspace's `artifacts/atomic-shadow-v4/`.
`d065-sample1/sample.json` SHA256
`5350d28d0d698e813d0b903e959ff42932a49e22fdbd1f2aea2605f973d9845e`.
Freeze preceded extractor edits and captured D-064 source and actual baseline
facts: 6 sample facts/6 records; full diagnostic scan 24 facts/18 clusters/24
records. No Code/Fly contestant replay or angle generation is involved.

Read-only reviewer annotated all 46 raw titles in `d065-sample-review1/review.json`
before seeing evaluated samples or the new extractor. It records asserted,
hypothetical, analysis, ownership, ambiguous subject, multi-clause and identity
traps. Prior project-context exposure is disclosed: this is AI headline-entailment
opinion, not blinded/human gold or external news verification. Expected fields
remain review artifacts; extractor inputs are raw titles/recognized vocabulary,
not these annotations or matrix answers.

## Generic changes and synthetic counterexamples

- Facts now carry exact offsets for subject, predicate, metric/object, instrument,
  period, scope and context; unavailable metrics/sessions remain `None`. Object
  and scope are separated rather than labeling the whole clause an object.
- Direct subject grammar replaces unbounded nearest-company inheritance. Explicit
  coordination needs a previously accepted fact; financial comma ellipsis needs a
  validated prior disclosure. Unknown intervening subjects are omitted. A joint
  company list cannot be reduced to its last recognized name.
- Finite product predicates need grounded product objects. Nominal/upcoming
  releases, hypothetical/negated/conditional/rumor statements and unsupported
  objects abstain. This can miss valid news; it is not a claim of complete NLP.
- Generic ticker annotations do not supply a second actor or clause. Generic
  issuance of period-qualified guidance remains separate from product releases.
- Stock movement uses market predicates, not supply verbs or global sentiment.
  `after-hours` is a phase rather than an `after` catalyst; phase is retained in
  provisional identity while `market_session` remains unknown.
- Catalyst/context spans stop at unrelated clauses. `despite`/`although` are
  preserved as `CONTRAST_REPORTED`, not invented causality; textual catalysts are
  retained by version/cluster but are not automatically structured catalyst facts.
- Workforce action/quantities have generic syntax. Numeric headcount 2024 is not
  automatically a year. Bare numeric years need local temporal evidence.
- Bound financial secondary values and estimate comparisons survive valid comma
  ellipsis. `EXPECTATION_COMPARISON` stores BELOW/ABOVE/MEETS while `direction=0`:
  missing estimates is not evidence of declining earnings. No company/ID/headline
  exceptions or teacher-derived questions/regex/lenses were added.

Synthetic failures encountered and corrected: ticker text equal to actor surface
was incorrectly selected as nearest subject; catalyst was lost after span trim;
after-hours became a causal boundary; rumor headers/negated product predicates
could be overclaimed; coordinated subjects nearest-bound to the last company.
Tests cover literal provenance, negative facts, explicit period/direction,
instrument/phase separation, publisher reaction versions/catalyst retention,
financial ellipsis/estimate semantics, and atomic shadow enabled/disabled producing
the same synthetic candidate keys/discoveries for both engines. Single-record
multi-fact input still emits no angle.

Targeted suite: **71 passed** (28 atomic, 3 probe, 30 graph/engine, 5 v4 engine,
5 post-run quality/regression). Full repository suite is not claimed. Probe tests
reject existing destinations and changed frozen sample membership/digests before
output creation. CLI matrix guard remains a CPython open hook; programmatic
`run()` and OS/native reads are outside this evidence scope.

## Shadow measurements and review limitations

Preserved `d065-shadow1` through `d065-shadow4` independently, each with
source snapshot, sample, full fact/cluster indexes, summary and runtime-read audit.
First two scans: 13 fact versions/9 diagnostic clusters/13 records, sample5/46.
Financial secondary support in shadow3: **17 fact versions / 11 diagnostic
clusters / 13 records**, sample **7 facts from 5/46 records**. These are extractor
diagnostics, not accepted events, relations, candidates or usable angles. A
lower count after tighter guards is not failure or success by itself.

Field review1 covers all 13 initial full-scan facts and all 46 sample statuses.
It found no false emitted fields in those reviewed facts, but seven facts had
missing secondary/catalyst/class information. Baseline errors included company
collapse for an employee litigant, nominal/conditional product releases, an
incomplete regulator object and a subsidiary-name collapse. Remaining misses
are classified as actor recognition, unsupported grammar, multi-event coverage
or intentional ambiguity/negative abstention. Do not convert these opinions to
population precision/recall or a usable-angle count. Later reviews remain separate
and compare actual field objects before reusing any opinion.

Final field review `d065-field-review3/results.json` checks **17/17 facts across
13 records**, all literal bindings; it finds zero false subject/predicate/object/
metric/instrument/period/direction fields in this AI review. Verdicts: 15 field-clean,
one forecast class-boundary caveat and one partial catalyst-recall gap. Previously
omitted profit and estimate-comparison clauses are recovered by generic rules;
the “sales fall short” catalyst remains textual because its issuer subject is
not explicitly bound. This is an unresolved coverage issue, not automatically
an intentional good miss. No human gold or population precision claim.

Final `d065-shadow4` freezes current source after a synthetic negated-product
guard. All actual fact and sample objects equal shadow3; the preservation/
provenance audit verifies every field before reusing review3 for shadow4. That
reuse is disclosed, not a new semantic review. Earlier field-review1/2/3 and all
shadow versions remain unchanged. Code review caught the joint-subject bug and
confirmed the generic abstention fix; remaining promotion blockers are identity,
class/coverage and unknown session rather than an angle-count threshold.

`d065-checkpoint1/integrity-audit.json` verifies 17 literal fact spans and **76
literal bound-field spans**, cluster membership/version/catalyst/context retention,
the frozen sample digest, all shadow source snapshots and current shadow4 source
equality. All 1,762 preexisting V4 artifact hashes still match the D-064 preservation
manifest. Shadow read-path audits show neither matrix reads nor reviewer-label
reads during extraction. `field-review-application.json` records shadow3→shadow4
actual-field equivalence and the limited review scope. All old and new artifact
directories remain immutable; reproduction helpers/source copies are external.

## Qualification status and next action

[ATOMIC_QUALIFICATION_V4.md](../experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_V4.md)
defines checks for literal spans, each bound field, distinct fact roles,
identity/versioning/catalyst retention, direction/negative synthetics and fixed
real-news coverage. Every check reports PASS/FAIL/UNRESOLVED. Unknown market
sessions, conservative nonmarket rewrite identity, absent event classes and
unreviewed/unsupported asserted misses keep promotion unresolved. No semantic
consumer was opened. Count alone cannot qualify this extractor.

The next mechanism stage must first store mechanism_family, source_fact_ids,
affected_party, decision_variable, a specific structured verification_target and
relation_status. Generic “are these related?” targets fail the gate; wording is
rendered only afterwards. Drop-one novelty later compares supported mechanism
stages, party/decision/phase/contradiction signatures, not role tags, IDs or wording.
Both stages remain designs, not newly active runtime implementations.

**No full Code/Fly replay in D-065**, because extractor/identity qualification is
still incomplete and the semantic frontend is unchanged. Last full qualified
source/replays are D-064 atomic4 at 9d1f7fd (1,554/1,555 emitted IDs; root AI sample
4 PASS/2 DUP/33–34 REJECT), not a certification of current source. No new matrix
regression was run without a corresponding new full replay; D-064 24/18 anchor
recovery remains history. Neither full usable counts nor ≥687 is proven.

Next bounded work: resolve raw-sample miss categories with generic synthetic
examples; broaden asserted subject/predicate/object/period coverage without
copying reviewed answers, and qualify nonmarket rewrite/session/catalyst identity
before any candidate consumer. Then structured mechanism → structural novelty →
coherent fresh 40/686 replay, actual-card review, hubs/duplicates and separate
post-run regression. Luna/holdout remain paused.

Commit/push this coherent source/tests/qualification/state checkpoint after final
field review and preservation audit. Exact commit and closeout verification live
in external durable memory, preserving previous memory/artifacts.
