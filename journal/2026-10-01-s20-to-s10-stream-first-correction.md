# 2026-10-01 - S20 to S10 stream-first signal-discovery correction

## Intent

Close the long-running S20 work block cleanly after the owner clarified the actual newsroom/FlyBrain objective, and leave a bounded S10 redesign handoff for a fresh session.

## Owner clarification

The desired FlyBrain role is:

1. watch broad investment-information streams from news, social/community, official sources, and similar places;
2. notice where activity itself starts to look like signal;
3. cheaply decide IGNORE / WATCH / ROUTE;
4. send only promising candidates to expensive semantic/editorial AI;
5. let the downstream AI decide what happened, whether it matters to investors, and whether to write a story.

The fly path is therefore an attention-allocation/scouting layer, not an SEC-event recognizer.

## Why Protocol v2 is no longer executable

Protocol v2 starts from known SEC events and constructs positive/negative episodes around those anchors.

That is useful for an event-detection experiment, but it conditions the field of view using the answer key.

This can bias LAB-001 away from the business question:

> Can the cheap detector discover where the stream deserves attention before the expensive reasoner already knows what event to inspect?

No model/benchmark has been run under v2, so the correction occurs before any result claim.

## Preserved work

### SEC

Live SEC acquisition completed successfully before this correction.

Preserve:

- `experiments/LAB-001-market-loom/manifests/poc-v2-sec-sources.json`
- `experiments/LAB-001-market-loom/manifests/poc-v2-sec-targets.json`

The target manifest contains:

- 84 development candidates;
- 113 tuning candidates;
- 105 holdout candidates;
- 302 total.

Under D-035 they become hidden auxiliary evaluation anchors only.

They must not:

- decide what the detector sees;
- select candidate windows;
- cap the main positive sample;
- be exposed as detector input.

### GDELT

Preserve the existing local GDELT cache, D-014 matcher, acquisition code, and ignored sidecar indexes.

The cache is reusable stream infrastructure.

Stop downloading data solely to finish the invalidated SEC-conditioned episode plan.

### Code/infrastructure

Preserve v2 code for reuse where semantics remain compatible:

- causal timestamp handling;
- deterministic ingestion/provenance;
- exact dedup helpers;
- temporal feature primitives;
- source hashing/manifests;
- Cost/Time instrumentation scaffolding.

Do not assume v2 sampling/labels/metrics automatically survive into Protocol v3.

## New controlling redesign artifacts

- `experiments/LAB-001-market-loom/signal_discovery_redesign_plan_v4.json`
- `experiments/LAB-001-market-loom/S10_SIGNAL_DISCOVERY_REDESIGN_V4.md`

These freeze the owner intent before new Protocol v3 evidence/design work.

## Protocol v3 direction

Protocol v3 must be stream-first.

It needs to freeze:

1. causal stream/candidate unit independent of hidden labels;
2. bounded free source mix;
3. blind independent reference for editorial-worthiness / important stories;
4. strong Code detector;
5. Fly detector;
6. LLM-everything semantic reference;
7. Code→LLM hybrid;
8. Fly→LLM hybrid;
9. Cost-Time-Quality metrics;
10. chronological split/leakage rules;
11. numeric go/no-go criteria.

## Source direction

Owner POC gates remain:

- investment relevance;
- mandatory source/API/license fee = $0.

Do not reopen production-like 100-issuer qualification.

Default bounded direction for Protocol v3:

- reuse GDELT as the existing free news leg;
- research the minimum viable free social/community leg;
- use official/primary sources where causally useful;
- if a historical social leg cannot be obtained under the $0 rule, explicitly design the smallest staged POC instead of reverting to SEC-conditioned event sampling.

## Evaluation correction

The hardest S10 problem is now the hidden reference protocol:

> How do we independently label whether a stream region contains an investment story worth editorial investigation/writing without using detector output to choose what gets labeled?

SEC can be one auxiliary lens.

It cannot be the whole definition of newsworthiness.

## State transition

Transition:

- from: `S20 — EXPERIMENT_LOCKED / episode_build_resumable`
- to: `S10 — LAB_READY / redesign_required_signal_discovery`

Reason:
- material change to experiment question, candidate construction, labels, evaluation, and comparator semantics.

## Evidence boundary

Not run:

- Code training/tuning;
- Fly training/tuning;
- LLM benchmark;
- hybrid benchmark;
- final holdout model evaluation;
- Recall/NTAR result;
- final latency/cost/quality result.

No benchmark evidence exists.

## Exact next action

Fresh session should start from D-035 and the v4 redesign artifacts.

Do not continue the v2 episode build.

Design and freeze Protocol v3, then return to S20 only after the full S10 exit gate is satisfied.

## Completion checks

- Targeted D-035 redesign-integrity tests: 4 passed.
- Full unittest suite: 125 passed, 0 failed.
- `git diff --check`: passes.
