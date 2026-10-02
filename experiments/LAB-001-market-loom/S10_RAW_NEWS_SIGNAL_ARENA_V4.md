# LAB-001 S10 — Raw-News Signal Arena v4

Status: owner-intent redesign; active after D-049.
State: S10 — LAB_READY.

## 1. Business question

LAB-001 must answer this question:

Given the same chronological stream of old investment news, which autonomous system — classical Code, connectome-constrained Fly, or Luna High — discovers useful emerging news signals most completely, accurately, quickly, and economically?

The purpose is NOT to compare who can threshold a signal score supplied by the referee.

The purpose is to compare who can observe ordinary news and discover structure/signal by itself.

## 2. Core correction

The referee must not manufacture intelligence for the contestants.

All three contestants receive the same raw historical news stream.

The referee MAY do only transport/integrity work:
- stable record id;
- causal observed-at timestamp;
- source identity/domain;
- headline/title when available;
- URL;
- raw text/snippet only if the same field is reproducibly available to all contestants;
- deterministic ordering;
- exact source-record integrity/de-duplication only when the same source record was ingested twice by transport error.

The referee MUST NOT provide:
- matrix/entity-pair candidates;
- topic clusters;
- semantic embeddings;
- N = news count;
- S = independent-source count;
- B = baseline;
- VolumeLift;
- SourceFactor;
- SignalScore;
- novelty score;
- growth/acceleration;
- precomputed WATCH/SIGNAL/ROUTE states;
- SEC anchors;
- market prices/returns;
- future information.

If any contestant wants N/S/B, a matrix such as "gold × cars", topic clusters, a baseline, deduplication, novelty, or a signal formula, that contestant must derive it inside its own system from the raw news it has causally observed.

This distinction is the primary fairness rule of v4.

## 3. Feed scope is allowed; signal shaping is not

The lab may bound the feed by a predeclared investment universe/source scope for tractability.

A feed-boundary rule is legal only when frozen before content/outcome inspection and when it does not create topic/matrix/signal labels.

Initial preferred POC scope:
- preserve the fixed ten-company investment universe from earlier LAB-001 work for tractability;
- use GDELT historical records associated with that universe under the already-audited surface guards;
- once a record is admitted to the feed, pass the raw record to all contestants without a shared topic/matrix/signal transformation.

The exact v4 development/tuning/holdout dates must be NEW and untouched by v3.1.
Selection must use availability/coverage only, never story content or previous detector outcomes.

## 4. Chronology and warm-up

All contestants operate statefully and causally.

At each 15-minute tick:
1. referee releases only news newly observable up to that tick;
2. contestant may update its own private state/memory;
3. contestant may emit zero or more WATCH/SIGNAL discoveries;
4. future news is unavailable.

A predeclared warm-up period is supplied as raw news to all systems before the scored interval.
Warm-up is not scored.

Warm-up exists so each contestant can construct its own notion of normality/baseline.

No baseline is supplied by the referee.

## 5. Contestant A — CODE-STRONG-v4

CODE receives the raw news records only.

It may use deterministic/classical methods implemented inside the contestant, for example:
- text normalization;
- token/n-gram/entity extraction;
- internal duplicate/near-duplicate grouping;
- internally discovered co-occurrence relations/matrices;
- source counting;
- internally maintained historical baselines;
- the owner's simple N/S/B signal formula as one candidate internal strategy;
- TF-IDF / MinHash / sparse lexical clustering;
- graph/co-occurrence statistics;
- CUSUM/change detection;
- classical ML trained only on development where permitted.

Important:
- no LLM;
- no external semantic judge inside CODE;
- any entity/matrix/topic extraction used by Code is part of Code and its CPU/RAM cost;
- thresholds/parameters tune on development/tuning only;
- final holdout is untouched.

The strong Code path must be selected by discovery performance, not "fewest routes at equal recall" alone.

## 6. Contestant B — FLY-BIO-v4

FLY receives the same raw news records only.

Because LPLC2/Giant-Fiber circuitry does not read natural language directly, FLY-BIO-v4 includes its own deterministic sensory front-end as part of the contestant.

The sensory front-end must:
- operate directly on raw news;
- be causal;
- use no LLM or external semantic model;
- not reuse Code's hidden matrix/signal outputs;
- expose sparse lexical/entity/source/co-occurrence channels to the Fly circuit;
- count all sensory-front-end CPU/RAM in Fly cost.

The biological core remains connectome-constrained around the pinned FlyWire FAFB v783 LPLC2→DNp01/Giant-Fiber topology.

The v4 Fly design should use temporal emergence/looming principles to discover changing patterns in its own sensory channels.

Unlike v3.1:
- WATCH must be retained as a first-class output;
- tuning objective must NOT prefer "fewest routes" merely because recall ties;
- the goal is signal discovery: high coverage + high precision + early detection;
- all global gains/decay/normalization/thresholds tune only on development/tuning;
- no per-entity holdout tuning.

## 7. Contestant C — LUNA-HIGH-v4

Luna High receives the same raw chronological news records.

Required:
- model: Luna;
- reasoning/thinking: High;
- no web/tools during the benchmark;
- no hidden reference labels;
- no SEC/market outcomes/future data;
- prompt and output schema frozen before holdout;
- private rolling memory/state is allowed only if generated from previously observed raw news and its cost/tokens are counted.

Luna must itself decide:
- what articles are duplicates/related;
- what entities/concepts are linked;
- what baseline/normal activity looks like;
- whether a new relation/topic is emerging;
- when to WATCH;
- when to emit SIGNAL.

Local Ollama/Gemma/Qwen is NOT an authorized substitute for Luna High in v4.

## 8. Common output contract — not common reasoning

Every contestant emits the same external schema so the referee can score it.

Per tick, zero or more discoveries:
- state: WATCH or SIGNAL
- discovery_id: contestant-local stable id
- label: contestant's own short description
- entities: contestant's own discovered entities/concepts
- relation: contestant's own description of the connection/pattern
- evidence_record_ids: raw news ids that support the discovery
- confidence: 0..1
- first_detected_at_utc

The referee does not require exact wording.

Code/Fly may emit machine-generated labels/top terms/cluster descriptions; natural-language fluency is not itself the target.

## 9. Hidden gold reference

A blind reference is required only for evaluation.

It is NEVER input to a contestant.

Gold construction happens after v4 windows are frozen and before contestant holdout outputs are inspected.

For each real discoverable signal/story/relation, record:
- gold_id;
- short description;
- entities/concepts;
- relation/matrix description;
- earliest causally observable timestamp;
- supporting raw news ids;
- last-support timestamp;
- importance class: INVESTIGATE or WRITE.

Zero-signal periods remain valid negatives.

The gold judge must be independent of the three contestants.
Luna High must not be its own sole judge.

Preferred reference process:
- two independent blind high-reasoning reviews of the raw feed;
- adjudicate disagreements;
- no Code/Fly/Luna outputs visible during gold construction.

## 10. Discovery matching

Predicted discoveries are matched one-to-one against hidden gold.

A match considers:
- causal timing;
- supporting-record overlap;
- entity/concept overlap;
- relation/topic meaning.

Exact string equality is not required.

The matching/adjudication method must be frozen before final holdout scoring.

## 11. Quantity + Quality are inseparable

Raw Quantity:
- GoldCount
- TrueDiscoveries (TP)
- MissedGold (FN)
- Recall = TP / (TP + FN)

Raw Quality:
- PredictedDiscoveries
- FalseDiscoveries (FP)
- Precision = TP / (TP + FP)
- MatrixMatchQuality = mean 0..1 relation/entity/evidence score on matched discoveries

Primary discovery score:

F2 = 5 * Precision * Recall / (4 * Precision + Recall)

Recall is weighted more than precision because missing a useful investment-news signal is costly, but precision still prevents "signal everything" from winning.

Then:

DiscoveryScore = 100 * F2 * MatrixMatchQuality

Consequences:
- many noisy alerts do not win;
- perfect precision with poor coverage does not win;
- high quantity with poor relation quality does not win;
- high relation quality with many missed signals does not win.

All raw counts remain in the final report.

## 12. Time

Measure two different times.

### Detection time
For every matched gold:
- earliest observable time;
- first contestant detection time;
- detection delay in minutes.

Report:
- median delay;
- p90 delay;
- percent detected within 15 / 30 / 60 minutes;
- misses separately.

### Compute time
Measure full contestant pipeline:
- wall time;
- CPU time where measurable;
- p50/p95 per tick.

For Fly, include sensory front-end.
For Code, include text/matrix/baseline logic.
For Luna, include model inference.

## 13. Cost

Raw cost must be reported before any composite score.

Luna High:
- calls;
- input tokens;
- output tokens;
- total tokens;
- billed/model cost when available.

Code:
- CPU seconds;
- peak RSS;
- RAM-GB-seconds where measurable.

Fly:
- sensory + circuit CPU seconds;
- peak RSS;
- RAM-GB-seconds.

Derived efficiency:
- cost per true discovery;
- compute/time per true discovery;
- tokens per true discovery for Luna.

A cross-system CostScore may be used only after a transparent compute-to-cost proxy is frozen before holdout.
Raw CPU/RAM/token/USD metrics remain authoritative even if the proxy is disputed.

## 14. Composite score

Primary scientific result remains the vector of raw metrics.

For the owner-facing scoreboard, freeze before holdout:
- DiscoveryScore: 70%
- TimeScore: 15%
- CostScore: 15%

OverallScore = 0.70*DiscoveryScore + 0.15*TimeScore + 0.15*CostScore

Requirements:
- TimeScore transform frozen on development/tuning;
- CostScore conversion/proxy frozen before holdout;
- no weights changed after holdout;
- final report includes sensitivity analysis so the conclusion cannot hide behind one weighting scheme.

## 15. New untouched split

v3.1 windows are contaminated for final v4 evaluation because their contents/results have been inspected.

v4 must select new windows.

Selection rules:
- candidate dates generated from source availability only;
- exclude every date/window previously used as v3.1 development/tuning/holdout;
- exclude any date whose story content has been inspected for v4 selection;
- deterministic seed/rule;
- freeze timestamps before gold/reference construction and before contestant tuning.

Recommended POC shape:
- one development window;
- one tuning window;
- one untouched holdout window;
- each scored window long enough to contain multiple emergent stories;
- each has the same predeclared raw-news warm-up duration.

Exact durations are finalized in S10 after estimating Luna High token/call feasibility without reading story outcomes.

## 16. Fairness

Fairness means:
- same raw records;
- same release clock;
- same allowed past history;
- same scored time window;
- same hidden gold;
- same output contract.

Fairness does NOT mean:
- same derived features;
- same matrix;
- same baseline;
- same algorithm;
- same internal memory format.

The entire point is to measure which system can create useful internal structure from ordinary news.

## 17. v3.1 status

All Protocol-v3.1 historical artifacts and D-046 results are preserved.

They are exploratory/audit evidence only.

They must not:
- choose v4 windows;
- tune v4 contestants;
- supply v4 hidden features;
- count as v4 final holdout evidence.

Do not delete or rewrite history.

## 18. State plan

D-049 returns LAB-001 to S10 because raw-news autonomous discovery materially changes the scientific contract.

S10:
- freeze v4 feed boundary, untouched split-selection algorithm, gold protocol, contestant constraints, scoring transforms, Luna High spec.

S20:
- implement raw chronological feed/replay harness and acquisition only.

S30:
- construct/freeze blind gold and validate chronology/leakage.

S40:
- build/tune/freeze CODE-STRONG-v4 and Luna-High-v4 on development/tuning only.

S50:
- build/tune/freeze FLY-BIO-v4 on development/tuning only.

S60:
- dry-run all three on non-holdout data; prove identical raw inputs and measurement instrumentation.

S70:
- execute untouched holdout once.

S80:
- calculate Qty, Quality, DiscoveryScore, Time, Cost, OverallScore; no retuning.

S90:
- owner decision from measured evidence.

## 19. Execution ownership

### Rex/ChatGPT session before handoff
- record D-049;
- write this v4 owner-intent design;
- update ROADMAP/current_state/README;
- preserve v3.1 artifacts as exploratory;
- checkpoint tests/git and push;
- do NOT execute a new v4 benchmark.

### Codex takeover
Codex has the Luna High execution capability and owns the implementation/execution phase:
- complete/freeze remaining S10 technical details without changing owner intent;
- implement v4 raw-news replay;
- select NEW windows using coverage only;
- implement Code-v4 and Fly-v4 autonomous raw-news contestants;
- implement Luna High runner;
- create blind reference before holdout;
- tune only development/tuning;
- run fairness gate;
- execute new untouched holdout once;
- score and generate owner report;
- checkpoint/push every state transition.

See CODEX_HANDOFF_V4.md.
