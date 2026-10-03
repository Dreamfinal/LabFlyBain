# Workforce direct reduction — D-068 narrow qualification

This module is isolated from Raw EventGraph V4 candidate discovery. It is a
bounded raw-headline extractor, not a replacement for the general shadow
extractor. Qualification evidence and final status are recorded in the D-068
journal and gate ledger. Quantity/fact count and corpus coverage are not gates.

## Qualified bounded scope

`WORKFORCE_DIRECT_REDUCTION_V1`, extractor `workforce-direct-reduction-v1`:

- One literal proper-name subject of one to four capitalized tokens, without
  ambiguous joint subjects, aliases, parent/subsidiary inference, ticker or
  possessive constructions.
- Initial finite clause: lays off/laid off N workers, employees or people;
  cuts N jobs; eliminates N positions; reduces workforce by X%.
- Positive integer counts, valid comma grouping, exact or more than/over GT;
  percentages exact and greater than zero through 100. Bare ungrouped19xx/20xx
  counts abstain within this scope, grouped2,024 can be a count.
- Optional literal Qn20xx period, not a future quarter relative to a valid
  timezone-aware observed timestamp; no invented period/session.
- A bounded neutral editorial colon header can precede the first clause.
  Finite assertion, attribution, epistemic/future headers and ambiguous colon
  constructions abstain. Later clauses do not donate subject, amount or period. Only independent
  capitalized other-subject story labels may follow structural comma/semicolon;
  modifying/epistemic/temporal/pronominal/same-subject tails abstain. Spaced dash
  is outside this bounded delimiter grammar.

`HEADLINE_ASSERTED_REDUCTION` means the headline asserts a finite reduction.
It does not assert independently verified completion, completion date, legal
status or that all announced job losses have already been executed.
Future/planned reductions, questions, conditionals, rumors, nominal aggregates,
guides, ambiguous actors and unsupported constructions abstain. A fund name
containing jobs/workforce alone does not create an action; an actual finite
predicate with a locally bound workforce object can qualify.

## Identity boundary

A definitive `SUPPORTED_EVENT_SIGNATURE` requires all of: literal actor (casefold/whitespace normalization only),
normalized amount/unit/comparison operator, generic direct-reduction action
family, explicit Qn/year, and literal `restructuring round N` occurrence.
Cuts/jobs, eliminates/positions and lays off/workers may be publisher versions
only under that complete compatible signature. Both source fact versions and
their literal fields/amounts remain available in a typed link. Changes in
quantity/bound, period, literal organizational actor or restructuring round
separate; actor+date+class or actor+amount alone never establishes a link.

Without occurrence evidence, identity is `UNKNOWN_OCCURRENCE`, unique per
record/fact. Do not count those keys as adjudicated unique events or use them as
definitive cross-record dedup. A known signature is supported only within the
frozen controls; no free-text occurrence reference, magnitude-update inference
or market-session logic is implemented.

## Guard and separation from evaluation

`extract_workforce_direct` is diagnostic. `extract_qualified_workforce` fails
closed unless the local policy allows exactly this SUPPORTED class/scope/version
and both source byte hashes match. Missing/malformed policy, unknown/partial
scope, version changes and missing/changed dependencies return no facts; no
fallback to general AtomicFact.

The runtime policy contains domain scope/version and source hashes. Case IDs,
expected fields, judgments, real witness IDs and matrix material are evaluation
references only and do not enter the extractor. The standalone probe calls with
raw title, record ID and observed UTC only. No mechanism, ranking, contestant
replay or single-headline angle is enabled here; the two-news contract remains.

Qualification checks:120 closed cases (29 positives/91 negatives),10 identity
controls and a real mixed-news witness. The isolated guard is tested with source
pins; final enabled-path results and immutable bundle hashes are recorded in the
D-068 journal/ledger. General WORKFORCE remains PARTIAL and AtomicFact SHADOW_ONLY.
One real positive and synthetic identity rewrites are bounded evidence, not
population precision. Byte pins use explicit LF checkout attributes for the
reviewed source/config/evaluation dependencies, and LF for .gitattributes itself.
