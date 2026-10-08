# D-116 — Synthetic-first fast experiment replan

Date: 2026-10-09 (Asia/Bangkok)
Base: `c5de69c2248d43c0183979cbed63a070dd36081d`
State: **LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99 archived unchanged**
Decision: **SYNTHETIC-FIRST FAST EXPERIMENT; protocol proposal only**

## Decision

Advance LAB-002 without waiting for historical social archives or a multi-week capture. Workstream A will use an original deterministic synthetic event stream and an independently authored Fly-inspired temporal mechanism. Workstream B will separately resolve rights for any real social data. B does not block A.

D116 is an S10 planning/prerequisite checkpoint. No controller was implemented or calibrated, no synthetic dataset or locked set was generated, no benchmark was run, and no protocol freeze or S20 transition occurred. This preserves the LAB-002 state-machine gates while removing external data and FlyWire rights from the immediate experiment path.

## Scientific question and limits

The question is whether an inexpensive stateful temporal attention controller can produce a useful advantage over a strong classical Code policy with equal evidence, route allowance, development opportunity, and resource accounting. The seven proposed synthetic families cover repetition, weak accumulation, re-novelty, sudden changes, high-volume noise, missing/irregular observations, and misleading bursts.

Any eventual result applies only to the defined synthetic temporal-attention arena. The candidate is **Fly-inspired**, independently authored, and is **not a simulation of the FlyWire whole-brain connectome**. Results cannot establish real social-news or investment-news performance.

## D116 design

- **Shared input:** original opaque generated events pass through one deterministic causal encoder; both policies get byte-identical numeric records and order. Hidden event truth stays in a separate evaluator sidecar.
- **Strong Code:** bounded adaptive EWMA/CUSUM and temporal accumulation with repeat memory and budget-aware ranking.
- **Fly-inspired:** independent habituation/recovery, novelty/re-novelty, weak-signal integration, and competition for attention. State persists across observations and resets only at declared episode boundaries.
- **Action and allowance:** `SKIP`/`ROUTE`; at most 8 ROUTEs per 256 ticks per episode for both candidates. Route savings caused by the cap alone do not count as intelligence.
- **Evaluation:** report quality, cost, and time together, with overall and scenario-family results. Continue only on a reproducible non-dominated synthetic result under the proposed practical margins; accept Code dominance or inconclusive evidence when supported.
- **Reproducibility:** specify an original addressable SplitMix64 generator, canonical JSONL, seed namespaces, disjoint held-out combinations, and separate hashes for observable tape and evaluator truth. D116 produces no data.

The complete Protocol V0, machine-readable plan, generator specification, and rights matrix are linked below.

## Rights and dependency verdict

Workstream A has no Bluesky, D099/D100, FlyWire, copyrighted-data, LLM, embedding, or external-code dependency as designed. The future PRNG, encoder, Code, Fly-inspired policy, and evaluator are independently authored. This is a dependency/provenance design verdict; implementation hashes and dependency inventory must be verified at S20/S40/S50.

Workstream B remains unresolved along separate dimensions: access, internal analysis, storage/reuse, deletion handling, publication/redistribution, and commercial use. D115's evidence does not grant those rights and also does not establish that all internal analysis is prohibited. No D099/D100 raw content was opened, and D116 made no new archive search. FlyWire v783 remains unqualified for commercial use under the current non-commercial license record; the independent candidate avoids it.

## Freeze-readiness checklist

- [x] Separate synthetic and real-data workstreams; A has no B dependency.
- [x] State claim boundary and no-connectome-fidelity rule.
- [x] Propose shared causal schema, SKIP/ROUTE contract, and hidden reference.
- [x] Name one strong Code family and one independent stateful Fly-inspired family.
- [x] Specify seven predeclared scenario families, deterministic generator, and split rules.
- [x] Propose equal route/resource budgets, joint quality/cost/time metrics, and practical continuation/stop criteria.
- [ ] Independent Rex/GPT review accepts or requests edits to Protocol V0 and its assumptions.
- [ ] Owner explicitly authorizes protocol freeze and a separate S20 checkpoint.
- [ ] S20 pins generator/harness/encoder and validates development/locked isolation before later S30–S90 work.

**Readiness:** ready for independent review, not ready for freeze. No fixture or controller implementation was created in D116; S10 mechanics-only allowance did not require generating data, and keeping the generator itself for S20 makes the eventual generated corpus/hashes reproducible from the reviewed specification.

## Exact next action

Submit this D116 commit for independent Rex/GPT review. Remain **S10 / UNFROZEN** until the review is resolved and the owner authorizes the protocol freeze. Then build and pin the synthetic generator, shared encoder, evaluator, and split controls in a distinct S20 checkpoint. Keep real social rights work in Workstream B and do not open D099/D100 raw content before its own gate.

## Artifacts

- `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D116.md`
- `experiments/LAB-002-social-news-radar/synthetic-attention-plan-d116.json`
- `experiments/LAB-002-social-news-radar/synthetic-generator-spec-d116.md`
- `experiments/LAB-002-social-news-radar/rights-dependency-matrix-d116.md`
- `STATE_MACHINE.md` — D-116 amendment for the synthetic-only S10 source gate.
- `journal/2026-10-09-d116-synthetic-first-replan.md`
- `experiments/LAB-002-social-news-radar/manifests/d116-synthetic-first-replan/checkpoint.json`
