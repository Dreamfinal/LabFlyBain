# Product change direct release — D-069 bounded scope

Owner selects PRODUCT_CHANGE_DIRECT_RELEASE_V1 as the second qualification
scope. This is a separate module/configuration; the D-068 Workforce bundle and
all ten pinned repository files are immutable. In particular atomic_facts_v4.py,
Workforce policy/probe/tests, qualification criteria and root .gitattributes
must remain byte-identical. New package-local EOL attributes affect new files
only. The existing AtomicFact/EvidenceSpan data structures may be imported
read-only; no general extraction machinery is expanded.

If a future change requires a shared dependency update, D-068 remains a
historical qualified version. Requalify every supported scope under a new bundle
before any semantic consumer. Never roll a hash forward silently.

## Declared narrow grammar

One complete finite headline, one literal capitalized actor and one grounded
object phrase with an explicit digital/hardware category and a bounded literal
capitalized reference. Category can precede/follow the reference. Optional new,
one hyphenated descriptor, finally and terminal period are literal grammar
features. They do not create sentiment direction, a unique product name or GA.

Finite actions: launches, releases, rolls out, unveils, adds support for.
The object remains the whole literal phrase, including descriptors; it is not
an inferred product brand/type or globally unique entity. Bare brands without
an explicit category and generic category nouns without a named reference
abstain. Supported nouns are browser, app/application, software, tool, feature,
update, phone/smartphone, tablet/laptop, processor/chip/CPU. Campaigns, events,
rocket operations, guidance, movies, labs and unsupported objects abstain.

Optional ordered suffixes preserve literal version, platform, geography, phase,
calendar date and release episode. Version identifiers are not quantities;
instrument/market session/metric remain absent and direction is neutral0.
Full-headline grammar intentionally abstains on attribution, modality, guide/
comparison, joint actors/products, wrappers and multi-clause/modifying tails.
No company/product/headline/record exceptions.

Final v2 qualification narrows typed qualifiers to literal for platform NAME and
in region NAME, with both marker and value spans. Bare for/in names abstain:
prepositions do not prove entity type and no name-based knowledge list is used.
Actor/object references exclude the frozen exact connective/prepositional/
attribution/action lexemes even in Title Case. finally is allowed only as the
bounded actor-to-action adverb. Genuine multi-token names remain literal.

## Phase and identity boundaries

- unveils: ANNOUNCEMENT, grounded in the finite predicate.
- adds support for: SUPPORT_CHANGE, grounded in the finite predicate.
- launches/releases/rolls out alone: phase unknown.
- GENERAL_AVAILABILITY requires literal for general availability; it is not
  inferred from actor/product/date or the release verb.
- PREORDER, REGIONAL_EXPANSION and DISCONTINUATION are outside this scope. Their
  controls abstain rather than collapse into a release or availability event.

A definitive signature requires actor + literal object/category + version +
platform + geography + known phase + explicit calendar date + release episode N.
Only literal case/whitespace normalization; no aliases. Unknown slots remain
unknown and prohibit definitive merge. Relative today is not an observed-time
proxy for event date. Source facts and each literal version remain in typed links.
Different version/platform/geography/phase/date/episode/actor/object separate.

Calendar dates must be valid ISO dates no later than the valid timezone-aware
raw observation converted to UTC. Invalid/naive observations and future or
invalid calendar dates abstain. Observation time never supplies an event date.
The GA qualifier is accepted only with launches/releases/rolls out. Combining
it with unveils/adds support for abstains as an ambiguous multi-phase assertion.

## Qualification and activation

The external two-sided casebook must freeze before new source implementation.
Positive controls, minimal pairs, rewrite/separation groups and real known-news
witnesses are evaluation evidence only. IDs/judgments never enter runtime.

A/B/C/D, independent review, tested fail-closed policy and a frozen dependency/
configuration/evaluation bundle are required for SUPPORTED. Fact count and
coverage percentage are not gates. Even after qualification, semantic consumer
and candidate graph remain disabled; no mechanism work until separately diverse
2–3 scopes demonstrate reusable qualification. No full contestant replay, matrix
regression, Luna or holdout work in this block. Two raw records AND headlines per
angle and the unproven687usable goal remain unchanged.

Final verdicts/hashes/limitations are recorded in D-069 journal and mutable ledger;
this declaration is not itself a qualification result.

## D-069 final evidence

PRODUCT_CHANGE_DIRECT_RELEASE_V1 is SUPPORTED only for the frozen narrow v2
grammar/identity boundaries. General PRODUCT_CHANGE remains PARTIAL and general
AtomicFact SHADOW_ONLY. Consumer/candidate integration remains OFF.

V2 329 closed outputs (47positive/282negative),19identity groups pass, as does
actual qualified API with diagnostic equality. Only one real positive among
22 frozen real controls; known-episode identity positives synthetic, not human
gold/unseen/population precision. Fourteen v1 typed-qualifier judgments were
explicitly superseded with NEW IDs/raw marker headlines and dated hash lineage;
historical v1 remains immutable. See the journal for failed baselines and limits.

Product bundle d069-product-qualified-bundle1 manifest
9f3a476784120befe04aa6205223559548c271ae2014816306566ed45cd0af20;
original Workforce bundle e3ff4ab15f73c3d8bf773ac8cb691eaf98f9cfb91bb9d54fcfc422f87d4a9f3c
and all ten pinned files/evidence remain exact. Verify full manifests and policy
bytes before reuse, not only API source hashes. No silent roll-forward.

Read [D-069 journal](../../journal/2026-10-04-d069-product-supported-scope.md)
and the mutable gate ledger for the current assessment; frozen external
casebooks/bundles contain the authoritative qualification judgments/bytes.
