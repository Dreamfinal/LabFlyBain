# Atomic qualification gate v1 — four independent dimensions

> **D-070 route status (2026-10-04): PAUSED / HISTORICAL.**
> This qualification contract and the D-068/D-069 bundles remain preserved
> evidence. Do not continue third-scope qualification, mechanism work, or angle
> replay from this document unless the owner explicitly reopens the angle route.
> Active work is defined by current_state.md and the D-070 characterization /
> dedup plans.


2026-10-04, D-066, superseding D-065's provisional checklist. Recorded **before
further extractor edits**. This is a development qualification contract, not a
competition protocol or evidence of a pass. The companion [gate ledger](ATOMIC_QUALIFICATION_GATE_V4.json)
records baseline assessment and class statuses. It is a declarative review
artifact, not a runtime configuration or an implemented consumer guard.
AtomicFact remains **SHADOW_ONLY**; candidate/ranking/cap24/output rules unchanged.

Neither fact count nor a percentage of the 686 records determines promotion.
A supported scope needs positive witnesses, correct identities and negative
controls; returning no facts cannot qualify it. Unsupported classes can remain
unsupported without blocking qualification of separately demonstrated scopes.
Do not reduce correctness to increase coverage or force unknown fields known.

## A. Field correctness

For every asserted fact in the frozen evaluation outputs:

- Subject, predicate, object, metric, **each quantity**, instrument and period,
  where asserted, have exact headline offsets/text. Scope/phase/context follow
  the same rule. Canonical values also declare the generic normalization rule
  and literal source. Quantity magnitude/unit and its measured metric/object
  bind locally; a year/quarter or another clause's amount cannot be borrowed.
  Each quantity requires its own evidence record: `quantity_id`, `fact_id`,
  `source_record_id`, literal span,
  normalized magnitude/unit (or unknown), normalization rule, measured-variable
  field/span reference, local clause bounds and change/comparison/absolute-value
  role. Direction association cites the bound predicate or explicitly states
  none. A measured-variable reference may explicitly be unknown (for example an
  estimate gap without an asserted metric); retain the literal amount but do not
  use it as a bound quantitative relation premise. Do not silently assign an
  unknown unit/measurement. Frozen controls
  include several amounts in one clause, amounts in neighboring clauses,
  period-shaped numbers, estimate gaps and headcount versus percentage changes.
- Nonzero direction cites the predicate, bound subject and metric/object plus
  its generic derivation rule. Legal `drops a lawsuit` is not a market decline;
  `misses estimates` is a comparison, not declining earnings. Neutral/unknown
  direction is distinguishable from an asserted increase/decrease.
- Unsupported fields abstain. Review checks entailment, not word occurrence.
  Spans cannot swallow unrelated clauses or delete necessary qualifiers.
- Coordination/financial ellipsis require a validated grammatical binding;
  subject, period and catalyst cannot inherit across unrelated clauses. An
  unnamed second company/regulator cannot become the first actor.

**PASS:** complete literal audit and field entailment review with no known false
assertion or unresolved material binding; positive witnesses for every supported
construction. **FAIL:** false field/direction, missing required provenance,
swallowed clause or unlicensed inheritance. **UNRESOLVED:** missing review or
ambiguous class/binding/evidence. Offsets alone cannot pass. AI judgments are
headline-entailment opinions, not human gold or population precision.

## B. Event identity

| Required behavior | Evidence before PASS |
|---|---|
| Publisher rewrites | Same event/subject/metric-or-object/period cluster as versions despite predicate paraphrases; retain all facts and source provenance |
| Distinct classes | Disclosure, forecast and reaction stay separate, including within one headline |
| Reaction magnitude updates | Evidenced common session/episode permits 3% and 7% versions; keep both values and catalysts |
| Catalyst retention | Different reported catalysts remain independently grounded annotations/facts; aggregation neither invents causality nor loses them |
| Separation controls | Different evidenced sessions, subjects, instruments, metrics/objects, periods or incompatible directions stay distinct; actor/class equality alone cannot merge nonmarket events |
| Unknown session | Remains `None`; availability day/crawl timestamp/phase cannot become session evidence |

Unknown session is allowed and does not itself fail A. Without evidenced common
session or a separately validated explicit same-event link, abstain from claiming
definitive same-reaction identity. Tentative diagnostic grouping may remain
tentative but cannot drive semantic dedup or pass a positive identity witness.
Generic headline evidence/permitted raw metadata can establish a link;
observed-at UTC day alone cannot. A reaction cluster with catalysts is not proof
of several new relations.

Any definitive common-event link has a record containing source fact/record IDs,
link kind (`EXPLICIT_EVENT_REFERENCE`, `REPORTED_UPDATE` or
`SUPPORTED_EVENT_SIGNATURE`), discriminating event attributes and exact evidence
spans or permitted raw-field paths/values plus the generic derivation rule. For
a supported signature, record the predicate/event-object/metric/period and other
attributes that discriminate the occurrence, with positive and near-miss negative
witnesses. Actor/metric/date equality, same publisher or URL host alone cannot
establish a link. A session claim additionally needs literal session evidence;
same-event linkage without that evidence leaves session unknown. Missing
discriminators mean tentative/abstain. Both sources' quantities and catalyst
provenance remain per-version, never replaced by an aggregate description.

**PASS:** merge and separation controls pass for each supported identity scope,
versions/catalysts survive, unknown paths are safe. **FAIL:** false definitive
merge/separation, class collapse, lost source/catalyst or invented session.
**UNRESOLVED:** proxy-only identity, missing rewrite/common-event/session evidence.
No dedup score or cluster count substitutes for these behaviors.

## C. Negative safety

Freeze adversarial inputs and expected permitted facts before the next edit:

- Sentiment without bound action/metric; positive words beside a real decline.
- Conditional/hypothetical/question/negated/rumor assertions and forecasts of
  actions. An asserted forecast is a forecast fact, not a completed action.
- Evergreen guide/comparison/nominal release versus an explicitly asserted
  launch/support change inside a guide. Tutorial imperatives do not assert
  events; do not ban every guide to avoid testing the legitimate event case.
- Joint company lists, comparisons, possessive rival/supplier/subsidiary phrases,
  tickers and independently asserted multi-company clauses.
- Cross-clause values/periods/catalysts, legal `drop`, capacity `cut`, headcount
  resembling a year and expectation-versus-direction confusion.

**PASS:** every frozen case produces exactly the permitted facts with **zero
false facts/fields/directions**; supported real clauses in mixed negatives survive.
Positive controls prevent blanket abstention from passing. **FAIL:** any false
assertion. **UNRESOLVED:** required family untested or missing adjudication.
Test count alone is insufficient. Preserve new failures; changing expected
judgments needs a dated rationale, never a silent edit to make a test pass.

## D. Coverage by class, not percentage

Each declared class has a status, bounded grammar/identity scope, witnesses,
negative controls and unresolved misses:

- **SUPPORTED:** A/B/C pass for the declared scope, with frozen real headline
  witnesses and class-separation review. Outside-scope constructions abstain;
  this is not universal language coverage.
- **PARTIAL:** rules/witnesses exist but binding/class/identity/evaluation remains
  unresolved. Diagnostic only until a specific scope is separately qualified.
- **UNSUPPORTED:** no implemented/evidenced qualified scope. No guessed fallback;
  future semantic consumers must reject it.

There is no minimum corpus percentage or total facts. Lexical sample buckets are
not class labels. Classify each real miss as supported-scope regression,
outside-scope grammar/actor limitation, intentional negative/ambiguity abstention
or unresolved; omission alone cannot establish an intentional miss. Missing
classes do not force implementation before supported scopes can qualify.

**PASS:** complete inventory/scope/evidence map, evidence for every SUPPORTED
claim and allowlist restricted to qualified scopes. **FAIL:** unsupported/partial
facts enter a consumer, fallback disguises a missing class, or SUPPORTED lacks
evidence. **UNRESOLVED:** missing scope/classification/adjudication. D can pass
with unsupported classes recorded; it cannot promote an extractor with no
supported scope.

Before a status advances, each qualified scope record must include `scope_id`,
class/status, grammar and identity boundaries, unsupported/abstain boundaries,
positive/negative case IDs, rewrite-group/separation-control IDs, real-witness IDs,
source/config hash, casebook/adjudication/result hashes and A/B/C verdicts. These
are evaluation references only. Current `diagnostic_scope` descriptions do not
serve as qualified scope IDs or evidence; the ledger has no qualified records.

Before activation implement a fail-closed guard: unknown class/scope, PARTIAL and
UNSUPPORTED are excluded. A narrower scope inside a PARTIAL class needs its own
SUPPORTED entry/evidence. Currently **no qualified scope or consumer is enabled**.
This policy is not a claim that a runtime guard has been implemented.

## Baseline assessment against v1 — not a new qualification run

| Dimension | Status | Existing evidence and blocker |
|---|---|---|
| A | FAIL | D-065's 17 fact spans/76 stored field spans are literal; quantities lack individual bindings/local measured-variable audit. Class caveat and partial catalyst recall also unresolved |
| B | UNRESOLVED | Proxy reaction rewrites/version retention tested; nonmarket rewrites and grounded common-session/safe unknown identity not qualified |
| C | UNRESOLVED | Many negatives in 28 atomic tests; complete family mapping/adjudication and guide-with-real-event control not yet frozen |
| D | PASS for inventory policy only | Nine implemented classes PARTIAL, three planned UNSUPPORTED; no SUPPORTED/allowed scope or enabled consumer |

A fails this new per-quantity provenance requirement; it does not revise the
historical stored-field audit or claim a newly observed semantic quantity error.
Class advancement must cite evaluated outputs, not regex/test presence.
No new semantic review, shadow scan or contestant replay claimed here.

## Frozen evaluation inputs

Keep D-065's 46-title sample/baseline/raw review; sample SHA256
`5350d28d0d698e813d0b903e959ff42932a49e22fdbd1f2aea2605f973d9845e`.
Six slots per lexical bucket except operations (four); these are inspection
strata, not gold event labels. Known development data remains development.

Next freeze a supplemental generic counterexample/identity casebook with field
judgments, positive rewrite groups, negative separations and expected abstentions
**before editing extractor/identity**. Include nonmarket rewrites, evidenced
session updates/different sessions and unknown-session ambiguity. Synthetic
actors are fictional; real raw titles/judgments stay external. Hash casebook,
sample, expected judgments, actor/alias config and source. Evaluation labels never
enter runtime. Additions/corrections get fresh versions; preserve failed cases.
No matrix-derived questions/rules or company/headline/ID exceptions.

The supplemental casebook manifest records its path/version/hash, each family's
case IDs, expected permitted facts/abstentions and positive controls, and the
dated adjudication rationale/hash. It is currently absent (`null` in the ledger)
and must be present before the next extractor edit, not backfilled after results.

## Promotion and extractor freeze

1. A/C pass for evaluated assertions/controls; B passes for every proposed
   semantic scope with no known defect/unresolved allowed-scope check. D passes
   with at least one evidenced SUPPORTED scope and explicit allowlist. Removing
   a failing scope needs a reviewed boundary/tested abstention, not hiding a
   failed assertion. Unsupported scopes stay barred.
2. Preserve a qualification manifest: gate/hash, extractor and actor/alias/
   normalization/identity dependency source/config hashes, sample/casebook/
   adjudication hashes, evaluator version, per-case results, class/scopes/statuses,
   allowed/excluded scopes and review limitations.
3. **Freeze the qualified extractor version first**, commit/hash and record it
   in DECISIONS/current_state. D-066 freezes the gate, not the extractor;
   D-065 is a baseline snapshot, not qualified/frozen extraction.
4. Only then develop structured mechanisms against that immutable bundle.
   Verify bundle equality each evaluation. An extractor defect stops mechanism
   tuning: return to shadow, preserve prior results, qualify/freeze a new bundle.
   Do not tune extractor and mechanism in the same experimental iteration.

Qualified extraction permits consumer development/validation, not angle-quality
certification or ≥687. Consumer activation also needs its guard/mechanism tests.

## Next stage: structured relation evidence, then rendering

Only after extractor/identity qualification, introduce an internal relation object:

```text
mechanism_family       generic mechanism category
source_fact_ids        grounded facts participating in this mechanism
affected_party         bound actor/party plus provenance, or explicitly unknown
decision_variable      specific quantity/constraint/choice under examination
verification_target    structured evidence task: party, variable, scope/period,
                       evidence type and what observation would test the link
relation_status        WATCH by default; directly reported link needs spans
```

Every structured field must trace to facts or a declared generic mechanism rule.
The evidence task may request new reporting; it must not invent a result. “Check
whether the stories relate” fails specificity. Actor equality and compatible role
labels alone do not supply a mechanism. Render angle and writer_question from
qualified fields afterwards; wording cannot rescue a weak relation. No teacher
question, regex, lens, relation hypothesis or expected answer is runtime input.

## Later stage: structural drop-one novelty

Construct an accepted AB signature from mechanism stages, affected parties,
decision variables, temporal phase and contradictions, with field provenance.
For an already bounded graph extension ABC, remove C's contributions and compare
the substantive signature with AB. Raw IDs, wording, extra source citations and
role-tag changes alone must not create novelty. If the reporting task is the
same, C is context. A new supported stage/party/decision/contradiction/phase may be
novel, including same-role progression. Unknown phase cannot become a new phase
by assigning a label. Do not enumerate all pairs/subsets of the corpus.

## Execution cadence

Use synthetic counterexamples and fixed real-news shadow measurements while
editing extraction/identity. Do not run a full Code/Fly replay for each small
change. At a coherent checkpoint, decide from gate evidence whether semantic
changes are ready; if they are, freeze source and run one fresh audited 40/686
cap24 per contestant, actual-card quality review, duplicate/hub diagnosis, then
separate matrix-v11 regression. Preserve intentional misses with reasons; do not
force 40/40 through exceptions. Full usable counts require full editorial review.

Shared EventGraph remains development scaffold. A formal independent-discovery or
attention-versus-ranking competition question still requires the owner to freeze
it. Luna/holdout stay paused; this checklist changes neither contestant meaning
nor the ≥687 usable-nonduplicate goal.
