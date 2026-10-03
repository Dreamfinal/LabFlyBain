# D-067 — Frozen casebooks and local quantity provenance in shadow

2026-10-04 Asia/Bangkok. Continued from main86baef2 with a clean tree before
casebook v1 freeze. Repository entry/current state, gate/ledger and prior
checkpoint instructions were consulted; the canonical external workspace and
memory were already resolved by the TopTeam helper. No repository team files.
S10 development, two distinct records/headlines per angle, known686 and shared
EventGraph scaffold remain unchanged.

## Intent and freeze order

Owner relayed GPT's D-066 review: freeze two-sided expected outputs, minimal
pairs, identity merge/separation controls, positive controls and hashes before
source edits. Quantity/local binding is first; then identity/session and negative
scope qualification. Supported scope requires an evidence bundle, fail-closed
allowlist and a qualified extractor dependency/config freeze before mechanism.

All artifacts below are under external `artifacts/atomic-shadow-v4/`, created
with fresh exclusive names. Raw development news and bulky synthetic cases are
not committed. [Casebook registry](../experiments/LAB-001-market-loom/ATOMIC_CASEBOOK_V4.md)
records exact casebook/manifest hashes and freeze times.

1. Authored v1 without calling the extractor. Read-only reviewer inspected raw
   titles and judgments, first52 then57 cases; added question, cross-record
   subject/metric/object separations and typed common-event-link controls before
   freezing. Draft revision2 is the first semantic v1, not a changed frozen v1.
2. `d067-casebook-v1`: 57 cases, eleven families, eleven identity groups,51
   quantity spans. Every case includes permitted facts and required abstentions;
   no extra facts/quantities allowed. All families have required positive controls.
   Clean86baef2 and six pre-edit source/gate files were snapshotted before source.
3. Added per-quantity provenance and an evaluation-only pinned closed-output
   probe. V1 baseline:17 PASS/40 FAIL, including43 missing-provenance failures,
   EPS misses and calendar-quantity errors. First quantity stage:57/57 closed
   PASS. Identity remains7 diagnostic PASS/2 FAIL/2 UNRESOLVED.
4. `d067-quantity-shadow1` scans the fixed46 sample and known686 development
   feed. Reviewer inspected eight quantity rows from six raw records plus three
   sample occurrences from two records. Found real omissions: Intel `over10%` became an exact magnitude;
   Alibaba `$2.66/Month` lost its time denominator. This invalidates a claim that
   v1 test passage alone qualified quantity extraction.
5. Authored v2 as a new version with dated rationale before fixing either
   omission. Retains v1 expected fact sets, adds nine near-miss controls and ten
   quantities; also freezes exact normalization/unit rules and grammatical
   clause spans. Read-only reviews1/2 checked all new controls and all61 spans.
   Both author revisions remain; no v1 file overwritten.
6. `d067-casebook-v2` freeze explicitly snapshots the uncommitted first quantity
   source SHA2e8699a21cfb2c213a0ee6ae30fd1cf3a1ad41db7328f9e82bd5171e45173eee;
   it does not claim a clean tree. V2 froze before the next source edit.
7. Strengthened evaluator, ran v2 baseline, then fixed source. Same frozen v2
   expectations: baseline17 PASS/49 FAIL, latest66 PASS/0 FAIL. Most baseline
   failures are newly required fields missing, not49 newly false facts. Identity
   diagnostics unchanged; this is no B pass or extractor promotion.

Judgments are AI headline-entailment reviews exposed to project context,
not blinded/human gold or population precision. Changed expectations require
a new casebook version and dated rationale; evaluator IDs/labels never enter
the extractor/runtime.

## Source and evaluator changes

`QuantityEvidence` retains each quantity's fact/source IDs, exact literal amount,
exact decimal/grouping/scale normalization or unknown, unit/rule, measured
variable field reference or unknown, local clause, level/change/estimate-gap
role, direction predicate when it is a change, and comparison qualifier/time
denominator spans. All fields originate in the local raw headline.

- Multiple amounts bind to their own financial/workforce/market fact and metric;
  an intervening different metric cannot donate its number. Explicit EPS gaps
  bind EPS; ambiguous gaps retain unknown measurement. Unknown measurement is
  diagnostic only and cannot be a bound quantitative relation premise.
- Calendar/date digits do not become amounts; an explicit forecast year before
  the outlook metric is a period, while `cuts2024jobs` remains a headcount.
- Prior/resulting levels remain separate from relative/absolute change, so a
  falling metric does not imply each level is a negative delta. Nonzero fact
  direction still requires literal subject/metric/predicate bindings.
- `over`/`more than`, `less than`, `about` preserve GT/LT/APPROX independently of
  movement direction. Explicit monthly price retains USD_PER_MONTH and its
  denominator without inventing a measured product-price variable. Stock/EPS
  price amounts differ from revenue monetary totals. These are bounded controls,
  not qualification of every quantity construction.
- Ticker colons cannot cut the subject's quantity clause. EPS joins existing
  diagnostic financial metric grammar for literal comparison/value controls.

The evaluator receives the full case only on its evaluation path and calls the
extractor with raw title/record/time plus actor/alias config. It checks closed
required and extra outputs, exact expected quantity fields/rules/clauses, literal
spans, source/field references, ID uniqueness and fact direction provenance.
Quantities match by literal span, so reordered evidence cannot swap prior and
resulting levels. Tests inject wrong fields/IDs/extra facts and blanket abstention.
Prose entailment and all unqualified grammar still require review.

No EventGraph candidate/ranking/cap/contestant/contract source changed. Identity
implementation is unchanged: nonmarket rewrite keys remain conservative raw
content, market clusters use a disclosed availability-day proxy and sessionNone.
Diagnostic identity checks report one positive financial rewrite FAIL, an
explicit different-session separation FAIL, and unknown/common-session groups
UNRESOLVED. Seven separation/class checks PASS only as diagnostic checks.

## Measured evidence and limits

`d067-quantity-shadow2`: same frozen46 titles and known686 feed,17 fact versions
from13 records,11 provisional full-feed clusters; sample7 facts from5 records.
Eight full-feed quantity rows from six raw records/three sample occurrences from
two raw records. Counts are diagnostic,
not an optimization target, accepted event count, angle count or precision.
Feed/sample hashes remain those pinned in D-065/D-066. CPython-open audit reports
zero matrix read attempts; this does not prove OS/native isolation. Casebook
evaluation intentionally reads its labels; the tested call boundary keeps them
out of extraction. No matrix regression or contestant full replay was run.

Latest casebook sources:

```text
atomic_facts_v4.py: 1bd731613f1d1aaf4b7c08a927bcb83b07e05720a8151eebc37efc7b4970dc53
atomic_casebook_probe_v4.py: a0d4526a1d09f14e18fd2933f3d96ada5cfda9faf9d967fe7a9c3bba0fde1cb6
angle_graph_v4.py unchanged: 3d0511316e587c30d5572bb4ebffc2cfc96a4b29511f73345c4c9d051ef1882b
atomic_probe_v4.py unchanged: c924953ee6845f3d026a058a7fd41d109c09ba754530c0b2d09faeaaa6cb2274
```

Review1 mislabeled c924... as the casebook evaluator; the immutable review is
preserved and review2/v2 judgment review records the erratum: c924... is the
real-news `atomic_probe_v4.py`, while first casebook evaluator was7d0626....

Read-only final reviewer inspected source/evaluator/tests and all eight real
quantity rows,17 fact IDs/eight quantity IDs and literal/variable/clause/bound/
denominator/direction/source references. No material defect found in this bounded
review; Q01/Q02 repaired. Review2 records remaining limits: the binding reference
field is validated rather than independently adjudicated by casebook, and
unsupported quantity grammar is not qualified. Reviewer reran49 atomic/probe
tests. This is a code reviewer role, not the paused Luna contestant or a new
blind editorial evaluation; no population precision claim.

Review2's `counts.quantity_records:8` denotes quantity fact rows, not distinct
raw records. Integration audit recomputes8 quantity facts/8 rows/**6 raw records**,
sample3 rows/**2 raw records**, and verifies all transcribed fact IDs. The review
artifact is preserved; this explicit erratum is also in the checkpoint audit.

Targeted tests:89 passed (38 atomic facts,8 casebook evaluator,3 real probe,
28 graph,2 angle engines,5 v4 engines,5 post-run quality). This is not the full
repository suite or qualification. Shadow-on/off candidate/discovery invariance
passes both Code/Fly. Commands from repo root with PYTHONPATH=src/Python3.14:

```text
python -X utf8 -m unittest discover -s tests -p test_atomic*.py
python -X utf8 -m unittest discover -s tests -p test_angle_graph_v4.py
python -X utf8 -m unittest discover -s tests -p test_angle_engines_v4.py
python -X utf8 -m unittest discover -s tests -p test_v4_engines.py
python -X utf8 -m unittest discover -s tests -p test_postrun_quality_v4.py
python -X utf8 experiments/LAB-001-market-loom/atomic_casebook_probe_v4.py --name d067-casebook-v2-quantity1
python -X utf8 experiments/LAB-001-market-loom/atomic_probe_v4.py measure --name d067-quantity-shadow2 --sample-name d065-sample1
```

Do not rerun these historical artifact names; choose new names. Preservation,
source/config hashes, local links, review and reproduction/closeout evidence are
in `d067-checkpoint1/`.

## Qualification and next action

Baseline D-066 A FAIL/B-C UNRESOLVED is retained in the ledger, not rewritten.
Current A quantity controls pass but overallA remains UNRESOLVED, including
unqualified grammar/class/catalyst and supported-scope review. B has the observed
diagnostic failures above. C closed66 assertions/abstentions pass, but per-scope
real/negative safety qualification remains UNRESOLVED. D remains PASS for
inventory/policy only:9 PARTIAL,3 UNSUPPORTED,0 SUPPORTED. Allowlist is empty and
not implemented; extractor is neither qualified nor frozen. Casebook/source
snapshots are reproducibility records, not a qualified bundle freeze.

Next: B identity/session/common-event-link implementation and C scope controls
against the frozen cases, maintaining catalysts and safe unknown-session
abstention. Qualify a bounded grammar/identity subset with positives, negatives,
rewrite/separation controls, frozen real witnesses, hashes and A/B/C verdicts.
Do not expand all twelve classes or raise fact counts to claim qualification.
Before mechanism, require at least one SUPPORTED scope, a tested fail-closed
allowlist and a frozen qualified extractor dependency/config bundle. No extractor
and mechanism tuning together; no full replay until a coherent semantic checkpoint.

Last full Code/Fly replay remains9d1f7fd:1,554/1,555 emissions and AI sample
4 PASS/2 DUP/33-34 REJECT, not usable. Distinct relationship/full semantic unique/
editor PASS counts remain unknown;687 unproven. Luna/holdout/native/API remain
paused; formal contest question needs owner decision. No competition rule changed.
