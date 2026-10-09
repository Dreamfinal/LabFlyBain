# D-123 — Rex/GPT independent D122 freeze-candidate review

Date: 2026-10-09, Asia/Bangkok.
Reviewed commit: acfb615661a1b566c0dfa18e7e933494605103b3.
Accepted predecessor: ee0e045ba28bd7f9c07e98206cb03961ba3a3cad.

**Verdict: ACCEPT D122 as a bounded B1/B2 S10 correction, NOT a freeze-
ready protocol in the exact committed bytes.**

Canonical LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 S99 archived.
The synthetic-first Workstream A is valid as a research direction.
Workstream B real-social rights remain unresolved and separate.
D123 does not freeze, enter S20, execute a controller or touch locked data.

## 1. Independent evidence and integrity

Reviewed D122 Protocol/spec/plan/golden vectors/test fixture/readiness/report/
journal/checkpoint, D121 review, the D121->D122 one-commit diff,
AGENTS/current_state/ROADMAP/STATE_MACHINE/LAB_CHARTER/DECISIONS, and the
D120 source contracts relevant to the changed scope.

At review startup HEAD == fetched origin/main == exact D122 SHA. Only known
unrelated untracked assets exist in the working directory.
Committed SHA/size pins pass: 11/11 current D122, 13/13 unchanged D120,
and 5/5 historical D121 at the appropriate commits = **29/29**.
DECISIONS committed Git bytes remain exact append-only; D122 diff --check
passes. Do not confuse CRLF working-tree presentation with committed bytes.

Fresh suites: D122 16/16, D120 9/9, D118 3/3, D108 mechanics 13/13,
social-radar 89/89: **130/130 PASS**. No D122 generator, controllers,
scientific benchmark, new labels or S20 transition exists. The D122 report
says 15 D122 focused tests; the actually committed suite has 16. This count
discrepancy is bookkeeping only, not a freeze blocker.

## 2. What B1/B2 corrected successfully

B1's published aggregate metric now satisfies
`false_deliveries = delivered - on_time_delivered_targets = 4-2 = 2`
and `requested = delivered + denied = 5 = 4+1`. False REQUESTS and false
DELIVERIES are independently categorized, and a static conservation test
now asserts both totals.

B2 improves the DEV comparison by first choosing for each Fly tuple the
highest-recall Code tuple within an absolute 0.005 route-fraction band (A),
or lowest-route Code tuple within an absolute 0.02 recall band (B), before
choosing one Fly pair. The 32x32 DEV grid, tie rules, NOT_MATCHED and
frozen locked tuple identities are preserved. The exact D121 equal-budget
and equal-recall examples are fixed.

D122 also preserves the original generator, seven families, feature schema,
no-oracle boundary, high-entropy seed custody, two locked batches, A5 S99
and scoped synthetic-only claims. This is worthwhile contract progress.

However, passing local aggregate arithmetic and equal-band matching does
not close the following independently reproduced contradictions.

## 3. FREEZE BLOCKER C1 — the action trace cannot occur under an 8-token quota

D122 golden-vectors-d122.json > metric_action_trace >
scored_population_example has five ROUTE requests, four deliveries and one
`QUOTA_EXHAUSTED` denial. The denied row (tick 13) claims quota_before=0.
The four delivered rows have quota_before values 8,7,6,5.

The frozen policy ledger starts each episode with eight tokens and denies
only AFTER eight prior delivered routes in the SAME episode. Therefore
any nonzero quota-exhaustion denial implies at least eight earlier delivered
routes in that episode, hence at least eight delivered routes in the total
scored population. Five total requests and four deliveries with a denial
are mathematically impossible under the stated ledger.

The trace is also ordered ticks 10,11,12,16,13 and gives no episode
boundary/identity to justify ordering or distinct quotas. The aggregate
example uses 1,024 opportunities (=four episodes), but even distributing
five requests over episodes cannot exhaust any 8-token quota.

D122 tests merely sum hand-labeled `delivered`/`denied` flags and check
`requested = delivered + denied`; they DO NOT replay the actual 8-token
harness rule or validate chronological order. B1's numeric correction is
right, but its claimed executable golden example remains invalid.

**Targeted fix:** supply one logically possible per-episode, chronological
action trace and run it through the real 8-token ledger; assert requested,
delivered, denied, true/false deliveries, late/duplicate/premature events
and all invariants from computed actions, not fixture-declared flags.
Keep quota-exhaustion testing separate if useful (it needs >=9 requests
in an episode). Preserve original protocol metrics rather than inventing
a new scientific task.

## 4. FREEZE BLOCKER C2 — symmetric matching still hides a globally dominating Code

The new Code-comparator envelope is restricted to
`abs(Code route - Fly route) <= 0.005` for A, and
`abs(Code recall - Fly recall) <= 0.02` for B.
It correctly chooses the strongest Code WITHIN those bands, but ignores a
Code configuration that is strictly BETTER in both quality and workload
because it lies outside a symmetric band on the favorable side.

Independent direct execution of the D122 test helper reproduces:

A:
- Code_0 recall=.90, route=.015625; Code_1 recall=.50, route=.03125.
- Fly recall=.80, route=.03125.
- D122 A selects Code_1 and claims Fly recall +.30 despite Code_0
  having HIGHER recall and HALF the route fraction.

B:
- Code_0 recall=.90, route=.0078125; Code_1 recall=.80, route=.03125.
- Fly recall=.80, route=.0234375.
- D122 B selects Code_1, claims a Fly workload reduction of .0078125
  despite Code_0 having HIGHER recall and LOWER workload than Fly.

These workloads are within the 8/256 delivery ceiling. The examples show
that a `PROMISING_SYNTHETIC_DIRECTION` verdict can still be produced from
a DEV-selected comparator that omits a globally Pareto-dominating Code tuple.
D122's CODE_DOMINATES check uses only selected frozen matched pairs, not
the strong Code frontier, so it cannot rescue this selection flaw.

**Targeted fix:** add a mandatory global Code-frontier dominance veto for
each candidate Fly operating point using all 32 already-scored DEV Code
tuples; or use Code-best-under-no-greater-route-budget for A and
Code-cheapest-at-no-worse-recall for B. Preserve predeclared tolerances as
reporting bands if desired, but NEVER declare Fly competitive when DEV
contains a Code tuple with recall >= Fly and route <= Fly, at least one
strict. Freeze the selected Code frontier/guards on DEV and evaluate the
same precommitted comparator on both locked batches, with no outcome-based
selection. Add the above counterexamples to the static tests.

## 5. FREEZE BLOCKER C3 — episode-ID PRNG slot rule is contradictory

D122 generator spec §A says target episode i and decoy i+16 share
`slot=i` and explicitly instructs applying that mapping to EVERY
stream/ordinal. §B allocates stream 7 to opaque episode IDs. §E says
`episode_id=raw(master,family,episode_index,stream=7,ordinal=0)`
and requires the episode IDs to be independently rekeyed.

If §A's universal slot mapping is followed for the stream-7 ID draw,
target i and its decoy i+16 obtain exactly the same ID because their
family, slot, stream and ordinal are identical. Independent evaluation
of the addressed formula over all seven families and 64 indices/family
produces 448 episode addresses but only **336 unique IDs**, including
112 duplicate target/decoy pairs. The evaluator sidecar is keyed by
episode ID, so this is an actual provenance/join hazard.

Using the LITERAL episode index rather than the shared pair slot for
stream-7 episode IDs yields 448 distinct IDs for the reviewed dev master
in an independent arithmetic check. But doing that needs an EXPLICIT
exception to §A's universal mapping. The two normative statements cannot
both be applied as currently written.

**Targeted fix:** separate pair-shared recipe draw address and unique
episode-identity address namespaces. Explicitly pin which stream/role/index
forms each ID and prove uniqueness/disjointness for all 448 dev IDs and
future locked batches before any corpus generation. Keep target/decoy
nuisance pairing intact; add static duplicate-ID rejection test.

## 6. Decision and shortest responsible next action

**NO_GO for protocol Freeze on D122's exact current bytes; ACCEPT its
bounded contract improvements and 130/130 tests as documented.**

These three findings are direct contradictions in the now-frozen candidate
contract, not style preferences, rights research or new synthetic arenas.
No need to revisit generator families, Fly mechanisms, A5, seed custody,
two-batch sample size, or source acquisition.

Recommend ONE strictly bounded D124 S10 targeted correction of C1/C2/C3:
(1) real chronological 8-token ledger trace,
(2) non-dominated Code Pareto comparator guard,
(3) unique episode IDs outside pair-shared PRNG address scope.
Synchronize Protocol/spec/plan/vectors/tests/readiness; preserve D122
historical artifacts, add negative-case unit tests, run regressions and
pin the new checkpoint. Return for independent binary FREEZE_CANDIDATE /
NO_GO and owner approval as a separate action.

D124 must not implement or calibrate Code/Fly, generate corpus/locked data,
touch social raw posts or FlyWire, change A5, freeze Protocol or enter S20.
D123 is an independent review only and does not approve such transitions.
