# LAB-002 Synthetic Attention Protocol V0 — D116 proposal

Date: 2026-10-09 (Asia/Bangkok)
Decision: D-116
State: **S10 / LAB_READY / UNFROZEN**
Status: **PROPOSED FOR INDEPENDENT REVIEW; NOT FROZEN; NO S20**

## 1. Question and claim boundary

> Can a cheap, independently authored Fly-inspired temporal attention controller provide a useful advantage over a strong classical Code policy under equal evidence and ROUTE/resource budgets?

This protocol tests temporal attention on original synthetic signals only. A positive result supports only a mechanism-level synthetic finding. It does not establish FlyWire/connectome fidelity, whole-brain behavior, news judgment, investment-news performance, or social-data performance. A negative result can reject this specified synthetic role; it cannot disprove all biological or navigation hypotheses.

## 2. Arena and evidence boundary

One deterministic original event generator emits opaque event observations. One shared causal sensory encoder emits the exact same bounded numeric record to both contestants. Policies return only `SKIP` or `ROUTE`. An isolated evaluator joins decisions to hidden event truth after the episode and computes metrics. Contestants never receive hidden event IDs, target labels, event-family labels, future observations, evaluator outputs, or a semantic score.

No Bluesky/D099/D100 content, FlyWire data/code/weights, external copyrighted corpus, LLM, pretrained embedding, semantic classifier, or answer-derived keyword/issuer rule is an input or dependency. The temporal mechanism is independently specified and implemented later from this protocol. It is not a FlyWire reconstruction.

## 3. Observable contract

The encoder consumes an event record containing only:

- `episode_tick` and elapsed time since the preceding observation;
- opaque deterministic `signal_key` and event multiplicity;
- observed numeric intensity and bounded feature-group ID;
- exact-repeat/reappearance status derived from the visible episode prefix;
- missingness/coverage flag and irregular-gap duration.

At each tick, the shared encoder emits fixed-width, versioned numeric features: current activity by fixed feature group, unique-key count, exact-repeat count, key novelty/reappearance indicators, elapsed-silence bucket, observed intensity summary, missingness, gap, and remaining episode ROUTE allowance. It uses only current and prior visible events; state resets only at the declared episode boundary. No feature is derived from evaluator truth. Code and Fly receive byte-identical records in identical order. Schema version, dimensions, clipping, normalization, and implementation hash must be frozen before S20.

## 4. Generator coverage and split

The generator has seven predeclared scenario families: (1) abundant low-value repetition, (2) important events preceded by individually weak signals, (3) meaningful re-novelty after a long quiet interval, (4) sudden high-value changes, (5) high-volume independent noise, (6) missing observations and irregular gaps, and (7) misleading activity bursts. Every family includes both target and non-target episodes where applicable; family-specific counts and parameter ranges are fixed before generation. The natural mixture and family weights are fixed before any contestant result. Challenge cases remain a separate diagnostic and never replace or inflate the primary mixture.

Development and locked sets use disjoint episode seeds and held-out combinations of event timing, signal keys, noise rates, gap patterns, and burst strengths. Development truth can be inspected only by the evaluator for mechanics checks; locked event truth and seed material are created after protocol review and remain evaluator-only until the one frozen run. No D099/D100 or A5 data/results are reused as locked evidence. No seed, parameter, episode, or family is replaced after results are seen.

The generator algorithm, integer ranges, scenario table, and stable seed-to-episode mapping are specified in `synthetic-generator-spec-d116.md`. D116 creates no episodes or locked dataset.

## 5. Candidate policy families (definitions only)

### Strong Code candidate

One bounded statistical family: per-feature adaptive EWMA plus one-sided CUSUM/change evidence, bounded leaky accumulation across observations, exact-repeat/dedup memory, and budget-aware ranking. Parameters and any small regularization grid are selected only on development episodes under a declared search budget. The baseline may use the same causal history and encoder features as Fly. It is not restricted to a single threshold or naive EWMA.

### Fly-inspired candidate

One independently authored stateful temporal attention mechanism with: (a) per-key habituation that suppresses repeated stimulation and recovers during silence; (b) novelty and re-novelty response; (c) bounded leaky integration of weak repeated evidence; and (d) competition for a fixed global attention/ROUTE budget. State persists across every observation within an episode and resets only at its declared boundary. The update equations, state limits, and parameter search budget must be written and frozen before S20. It uses no FlyWire/connectome structure, weights, code, or training data, and must be described as Fly-inspired only.

### Workload reference

`ROUTE_ALL` is reported as the no-filter workload reference; it does not compete for the capped contestant budget. Also report the fixed-quota mechanical point so quota-induced savings cannot be mistaken for discrimination.

## 6. Equal budget and execution

Both contestants process every shared encoded observation once and receive the same development episodes. Each gets at most **32 candidate configurations**, each scored once across the complete development split; no extra manual retries or family-specific search. Each may issue at most **8 ROUTEs per 256 observed ticks** (3.125%), carried forward within an episode; unused quota is not transferable between episodes. Both have the same **100 ms policy CPU per 256-tick episode**, **64 MiB peak policy RSS**, and single-core execution envelope. Encoder cost is measured separately and included in end-to-end cost. The same quota, episode boundaries, ordering, and missingness apply to both. ROUTE attempts count even when repeated or false. Compare score-versus-workload curves as well as the equal-quota point; quota compliance alone is not evidence of useful selection.

The encoder and each policy are timed separately and end-to-end. Report process CPU, wall time, peak resident memory, feature-processing overhead, number of observations, ROUTE attempts, and queue/backlog delay. If host timer resolution cannot support per-tick claims, aggregate over a predeclared sufficiently long replay and report timing as inconclusive when resolution-limited.

## 7. Hidden reference and metrics

The evaluator retains target-event identity, event importance class, earliest target-causal observation, episode family, and expected repeat/burst/noise status. These are generated labels, not contestant inputs. Primary reporting is macro-averaged across the seven families and overall, with raw counts and seed-level paired intervals.

Report together:

- target-event recall and missed target events;
- false ROUTEs per 1,000 observations and false ROUTE fraction;
- route fraction and recall-versus-route-workload curve;
- repetition suppression and re-novelty recovery;
- weak-signal accumulation recall and its false-route burden;
- signal-to-ROUTE delay from the first causally sufficient observation;
- noise/burst robustness, missingness and gap-stratified recall;
- CPU/wall time, peak RAM, encoder overhead, ROUTE attempts, and backlog.

No single metric can establish a win. Aggregate and family-level results must both be shown. A quota ceiling is not credited as learned workload reduction; useful discrimination must improve recall or reduce routes at matched recall.

## 8. Provisional continuation and stop rules

These are proposals for review, not frozen thresholds. Continue to an authorized real-data rights gate only if a post-freeze reproducible result meets either condition on the locked synthetic mixture and is not driven by one family: (A) Fly-inspired improves macro target recall by at least 5 percentage points at matched ROUTE fraction (within 0.5 percentage points), or (B) reduces ROUTE fraction by at least 10% relative at matched recall (within 2 percentage points). In either case, there must be no more than 25% regression in median policy CPU or peak RAM, no budget violation, and the direction must reproduce across independent locked seeds and at least five of seven families.

If Code dominates Fly on recall/workload and resource use with no qualifying non-dominated Fly point, recommend stopping this Fly-inspired role. If intervals cross both practical thresholds, fewer than five families support the direction, metrics are resolution-limited, or the generator/evaluator parity fails, report **INCONCLUSIVE** or **INVALID** as applicable; do not tune on locked data. Any later social-data experiment requires its own separate rights gate and protocol authorization.

## 9. Lifecycle and freeze readiness

D116 remains S10. Independent review must resolve the proposed schema, generator ranges/split, policy equations/search parity, 8/256 quota, resource accounting, and thresholds. Only after review and explicit freeze authorization may a separate S20 checkpoint build and pin the synthetic generator, shared encoder, harness, and development/locked separation. Then proceed sequentially through S30–S90. D116 does not implement or calibrate controllers, generate locked data, run a benchmark, freeze V0, or open S20.
