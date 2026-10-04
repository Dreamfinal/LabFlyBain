# Atomic fact / event identity plan — approved internal boundary

> **D-070 status: PAUSED / HISTORICAL.** This file documents the old angle route.
> Do not resume it as the active handoff. Read current_state.md and the D-070
> characterization/dedup plans first.


2026-10-04, following D-064 quality diagnosis. The owner approved internal AtomicFact development while retaining the existing output contract. GPT's advice was relayed by the owner in this session; it is design advice, not measured evidence.

## Recorded owner boundary

**Approved development scope:** add atomic facts internally, retain the current output contract requiring at least two distinct raw records / two distinct headlines and genuinely distinct event identities. A headline can contain multiple facts, but facts from a single headline do not alone satisfy an emitted-angle gate. Single-headline angles can be diagnostic proposals only; a future contract change requires a new owner decision. Keep shared EventGraph as a development scaffold; do not turn this into an independent Code-vs-Fly discovery claim. No matrix runtime, Luna, holdout or final benchmark.

**Alternative requiring a contract amendment:** allow an angle supported solely by multiple distinct facts from one raw headline. This would change `ANGLE_CONTRACT_V2.md`, schema/validator duplicate-headline guards, editorial counting, and comparison with earlier trials. Do not implement this alternative without explicit owner authorization and a new decision.

Both preserve the business goal: count distinct, useful reporting questions and mechanisms after editorial review, never all combinations or paraphrases. Formal attention-vs-ranking versus independent-discovery competition remains a separate owner choice, not resolved by either option above.

## Staged implementation under the approved boundary

1. **Atomic facts within the extractor.** Store fact class, subject/instrument, predicate, metric, direction, quantity, period/session, object/scope, source record, and exact title span. Keep unknown fields unknown. Preserve separate disclosure, forecast, market reaction, analyst view, operating/regulatory/customer/product/workforce facts even when they share one headline. Keep legacy title-event count separate from atomic-fact and event-cluster counts.
2. **Versioned event identity.** Reaction versions share subject/instrument, session and predicate direction. A percentage revision is an update, not a new angle. Catalyst facts remain separate with their own provenance; a reaction cluster can have several catalyst edges. Missing subject/session binding cannot be guessed from word sentiment. Different sessions, directions, disclosures or forecast periods must survive dedup.
3. **Structured relation evidence.** An actor is an anchor. Store mechanism family, bound fact roles, affected party, decision variable and verification target before ranking/rendering. Generate targets from observed facts using generic mechanism ontology; never copy matrix questions, regex/lenses, hypotheses or expected answers. Compatible role labels or lexical overlap alone cannot prove a relation. WATCH is default; direct-link evidence must bind both sides.
4. **Drop-one novelty for bounded extensions.** A third event must connect to a meaningful existing relation. Compare mechanism, role path, affected party, decision variable, phase, contradiction and scope with each meaningful two-event subset. If removing C leaves the substantive reporting task unchanged, store C as context, not a new angle. Same-role progression can be novel when the observed phase/constraint actually changes. Do not enumerate all subsets of the feed.
5. **Editorial identity.** Dedup by event clusters plus mechanism/party/decision/question signature. Additional sources update evidence. More than one angle per evidence set can be justified by different reporting variables/evidence requirements, but do not add automatic lenses. The present canonical one-lens scaffold remains unchanged until this representation is qualified.

## Synthetic acceptance checks before a fresh replay

- Forecast reduction plus stock fall retains two fact identities; several publisher recaps merge the reaction without deleting the forecast.
- Same-session 3% then 7% decline updates one reaction; reversed direction or next session remains distinct.
- Inflation and company-outlook catalysts survive aggregation into one index reaction cluster.
- Dropping a lawsuit is legal action, not a stock drop; cutting energy use does not imply negative financial direction.
- Role-compatible but unrelated products at one organization do not earn a relation without a bound mechanism/verification target.
- Workforce/market, reliability/financial and regulation/partnership can survive without shared topic words when bound facts support a testable mechanism.
- Adding another recap to AB does not create ABC; adding an independently grounded downstream cost can create a changed reporting task.
- Same-role regulatory progression can change an availability constraint; different role tags alone do not establish novelty.
- Launch/support-change facts in a tutorial survive internally when grounded; evergreen advice does not manufacture an event.
- Output still needs two distinct source-headline groups under the recommended option. All counted angles require individual editorial verdict and duplicate resolution.

## Evaluation sequence

Keep AtomicFact in shadow until [qualification gate v1](ATOMIC_QUALIFICATION_V4.md): A field correctness (including quantities), B event identity, C negative safety and D coverage by declared class/scope. The [ledger](ATOMIC_QUALIFICATION_GATE_V4.json) currently has nine PARTIAL and three UNSUPPORTED classes, no SUPPORTED scope. Neither fact count nor corpus coverage percentage can qualify extraction; unsupported classes need not be filled to qualify a demonstrated scope. Unknown session remains unknown, never inferred from availability day. Before the next extractor edit, freeze the supplemental generic counterexample/identity casebook alongside the fixed real sample.

After the gate passes for the proposed scopes, **freeze the qualified extractor/dependency/configuration bundle first**, then develop structured mechanism/verification against that bundle, and structural drop-one novelty afterwards. Do not tune extractor and mechanisms simultaneously. An extractor defect stops mechanism tuning and returns to shadow qualification with a fresh bundle. Future consumer activation requires a tested fail-closed scope allowlist; unsupported, partial and unknown scopes cannot supply relation premises. This is the specified policy, not an implemented atomic consumer. Do not full-replay Code/Fly for every small extractor edit. At a coherent semantic checkpoint: fresh audited Code/Fly 40/686 cap24 → actual-card samples → false-positive/duplicate/hub diagnosis → separate post-run 40-PASS regression. Preserve all results, including intentional misses. A missed training example is not automatically a bug: review the specific miss and record `REGRESSION_MISS_BUG`, `REGRESSION_MISS_INTENTIONAL`, or unresolved with reasons. Do not label these from anchor-count changes alone. Do not optimize cap until identities and relation novelty are trustworthy.

The internal foundation is implemented in `atomic_facts_v4.py`. D-065 adds literal field bindings, separate object/scope/instrument/unknown session, bounded catalyst/contrast context, negative/ambiguous-subject guards and generic financial secondary facts. Availability-day market identities remain unverified proxies and nonmarket identity remains conservative. D-066 records the gate before further code edits; individual quantity provenance/measurement binding is not qualified. Structured mechanism fields, qualified identities/catalyst facts and drop-one novelty remain future stages. Candidate discovery still uses the legacy title-event graph. This stage claims neither qualified atomic discovery nor 40/40 recovery nor 687 usable angles. See D-064 for prior full replays and D-065 for shadow measurements.
