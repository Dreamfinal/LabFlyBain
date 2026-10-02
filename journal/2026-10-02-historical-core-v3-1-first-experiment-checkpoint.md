# 2026-10-02 — Historical core v3.1 first experiment checkpoint

## Intent

Owner explicitly redirected LAB-001 away from waiting on prospective Hacker News collection and toward starting the experiment immediately with old news.

The work block therefore:
1. replaced the blocking prospective Phase-A path with a bounded historical GDELT core POC;
2. built and labeled the historical dataset;
3. froze strong Code and connectome-constrained Fly comparators before holdout;
4. executed the first cheap-detector holdout tranche;
5. audited a skipped state-machine gate and repaired the active state back to S40 before any semantic holdout inference.

## Durable decisions

- D-039: defer HN/social to Phase B; historical news must not be blocked.
- D-040: freeze Protocol v3.1 historical core.
- D-041: historical dataset passes S20 and advances to S30.
- D-042: blind reference labels freeze; advance to S40.
- D-043: freeze CODE-STRONG and FlyWire v783 LPLC2→DNp01 topology; advance to S50.
- D-044: freeze FLY-BIO global parameters; advance to S60.
- D-045: tuning-only fairness dry run passes; advance to S70 cheap-detector tranche.
- D-046: preserve first real cheap-detector holdout result.
- D-047: freeze equivalent semantic packages.
- D-048: audit reveals the S40 LLM-baseline gate was skipped; preserve D-046 as preliminary pairwise evidence only and return the active state to S40 for semantic-baseline repair.

## Historical Phase-A contract

Active:
- experiments/LAB-001-market-loom/PROTOCOL_V3_1_HISTORICAL_CORE.md
- experiments/LAB-001-market-loom/frozen_config_v3_1_historical_core.json

Phase A:
- GDELT-only;
- ten fixed pilot issuers;
- three fixed eight-hour historical replay windows:
  - development: 2018-10-17 16:00–24:00 UTC;
  - tuning: 2019-08-21 16:00–24:00 UTC;
  - holdout: 2020-02-18 16:00–24:00 UTC;
- eight 15-minute warm-up bins;
- six causal temporal features;
- no SEC-conditioned candidate construction;
- HN/social deferred Phase B.

Window choice was based only on cached-file coverage before detector/reference inspection.

## Acquisition / dataset

Only 37 GDELT bins were initially missing across the three 40-bin source windows.

They were fetched successfully.

Final:
- 120 / 120 frozen source bins available;
- 30 feature files;
- 960 unconditional issuer×15-minute feature rows;
- 30 detector-independent reference bundles;
- development-only robust scaler;
- zero dataset-integrity errors.

Dataset manifest:
- experiments/LAB-001-market-loom/manifests/historical-core-v3-1-dataset.json

Ignored local materialization remains under:
- data/processed/historical-core-v3-1/

## Blind reference

Reference labeling was completed before detector outcomes were opened.

Frozen counts:
- development: 12 stories across 4 issuers;
- tuning: 17 stories across 7 issuers;
- holdout: 13 stories across 7 issuers.

Holdout sufficiency gate:
- required >=6 stories across >=3 issuers;
- observed 13 stories across 7 issuers;
- pass.

Reference manifest:
- experiments/LAB-001-market-loom/manifests/historical-core-v3-1-reference-labels.json

No detector outputs, SEC anchors, or market outcomes were included in reference bundles.

## Strong Code baseline

A serious baseline was run, not a strawman.

Candidates:
- CODE-CUSUM;
- CODE-HGB using HistGradientBoostingClassifier.

CODE-HGB environment dependency:
- numpy 2.5.3;
- scikit-learn 1.9.1.

On tuning:
- both CODE-CUSUM and CODE-HGB achieved 17/17 story recall;
- CODE-CUSUM required 80/320 routed ticks;
- CODE-HGB required 172/320 routed ticks.

Frozen CODE-STRONG:
- CODE-CUSUM;
- activity_weight = 0.5;
- growth_weight = 1.5;
- source_weight = 0.5;
- decay = 0.0;
- drift = 0.0;
- threshold = 8.0.

Holdout was not loaded during Code selection.

Artifact:
- experiments/LAB-001-market-loom/manifests/historical-core-v3-1-code-baseline.json

## FlyWire v783 topology

A public reference repository using FlyWire FAFB v783 was inspected and pinned locally only for source verification:
- https://github.com/vaibhavkedarisetti/fruit-fly-lab
- commit 26672e06427c12c61536ce1bd93dae7442944681

The repository documents primary FlyWire data from:
- https://codex.flywire.ai/api/download

Pinned derivative binaries:
- connectome.bin SHA-256 778138556a1fb0c78c76bd46861f582fb5598c63465940c4ff8b6f5f31cd531e
- meta.json SHA-256 0125797a27e4f682a0cf2115248e855c74c83b1c68b34e93426b251dc7ccb1e6

Extracted real LPLC2→DNp01 topology:
- annotated LPLC2 neurons: 210;
- LPLC2 with direct DNp01 edge: 127;
- direct edges: 127;
- direct signed synapses: 1,177;
- all direct edges excitatory;
- DNp01 target 720575940622838154: 495 synapses / 0.4205607477;
- DNp01 target 720575940632499757: 682 synapses / 0.5794392523.

Manifest:
- experiments/LAB-001-market-loom/manifests/flywire-v783-lplc2-gf.json

The market-feature projection is explicitly an engineering abstraction; it is not claimed to map market variables onto literal visual receptive fields.

## FLY-BIO freeze

Spec:
- experiments/LAB-001-market-loom/FLY_SPEC_V3_1.md

Allowed tuning remained global only.

Frozen tuning operating point:
- global excitatory gain: 0.5;
- global inhibitory gain: 2.0;
- state decay: 0.0;
- normalization constant: 0.5;
- ROUTE threshold: 0.5;
- WATCH threshold: 0.25.

On tuning:
- 17/17 story recall;
- 59/320 routed ticks;
- 13 reference-negative routes.

Holdout was not loaded during Fly tuning.

Artifact:
- experiments/LAB-001-market-loom/manifests/historical-core-v3-1-fly-freeze.json

## Fairness gate

Before the cheap-detector holdout execution:
- dataset hash pinned;
- reference-label hash pinned;
- Code freeze hash pinned;
- Fly freeze hash pinned;
- both systems consumed the same 320 tuning rows;
- same 10 issuers;
- same six numeric features;
- same active-tick semantics;
- route masks both length 320;
- holdout_loaded=false.

Artifact:
- experiments/LAB-001-market-loom/manifests/historical-core-v3-1-benchmark-ready.json

## First real cheap-detector holdout result

Result:
- results/historical-core-v3-1-local-holdout.json

Holdout:
- 320 issuer×ticks;
- 218 active ticks;
- 13 frozen reference stories;
- 9 WRITE stories.

CODE-STRONG:
- story recall 12/13 = 0.9230769;
- WRITE recall 8/9 = 0.8888889;
- route count 88;
- active-route fraction 0.4036697;
- reference-negative routes 38;
- p95 local decision latency ~0.0003975 ms/tick.

FLY-BIO:
- story recall 13/13 = 1.0;
- WRITE recall 9/9 = 1.0;
- route count 67;
- active-route fraction 0.3073394;
- reference-negative routes 27;
- p95 local decision latency ~0.0019681 ms/tick.

Paired measured differences:
- Fly story recall +7.69 percentage points;
- Fly routes 21 fewer;
- Fly route reduction versus Code 23.86%;
- Fly reference-negative routes 11 fewer;
- Code p95 local decision path ~4.95× faster.

Interpretation boundary:
- this is a small POC;
- both local decision latencies are extremely small in absolute terms;
- this is not a final FlyBrain business verdict;
- it is preliminary pairwise cheap-detector evidence because D-048 later found the semantic-baseline state gate had been skipped.

No Code or Fly parameter may now be changed without invalidating this holdout.

## Semantic packages

Equivalent holdout packages were frozen after D-046:
- active packages / LLM-everything planned: 218;
- Code→LLM subset: 88;
- Fly→LLM subset: 67.

Every package:
- same issuer;
- causal trailing evidence only;
- no reference labels;
- no SEC anchors;
- no market outcomes.

Manifest:
- experiments/LAB-001-market-loom/manifests/historical-core-v3-1-semantic-packages.json

## State-machine audit and repair

After D-047, the state machine was re-read.

S40 exit gate requires both strong classical Code and an LLM baseline reproducible/frozen before S50.

Historical fast-path execution had frozen Code and advanced through Fly/fairness/cheap-detector holdout without first freezing a semantic LLM baseline.

D-048 therefore:
- records the process-order deviation explicitly;
- preserves D-046 as measured pairwise evidence only;
- stops further semantic holdout work;
- returns the active state to S40;
- forbids any Code/Fly/data/reference retuning during repair.

No semantic holdout inference has been executed.

## Free local semantic baseline

Paid OpenAI API credentials were not present in the machine environment.

A free local route exists through Ollama.

Installed standard general-purpose candidates were inspected without using holdout semantic outcomes.

D-048 predeclared model-selection rule:
- choose largest installed standard general-purpose instruction model;
- exclude custom roleplay/persona, translation-only, embedding, or organization-specific fine-tunes.

Selected:
- Ollama runtime 0.32.9;
- gemma4:12b-it-qat;
- listed model id 38044be4f923;
- gemma4 architecture;
- 11.9B parameters;
- Q4_0;
- context length 262144;
- local billed API cost USD 0.

Frozen semantic spec:
- experiments/LAB-001-market-loom/SEMANTIC_SPEC_V3_1.md

Generation:
- temperature 0;
- seed 20261002;
- num_predict 96;
- no web/tools;
- JSON output.

A single model-load smoke was attempted but produced no output before the process disappeared. No semantic result artifact was written. This is transport/runtime evidence only, not a model-quality result.

Environment checkpoint:
- experiments/LAB-001-market-loom/manifests/historical-core-v3-1-environment.json
- experiments/LAB-001-market-loom/requirements_v3_1.txt

## Active state at handoff

S40 — BASELINES_READY
status: historical_core_llm_baseline_repair

## Exact next action

1. Keep all Code/Fly/data/reference/holdout artifacts immutable.
2. Run the frozen Gemma local semantic editor on the 160 active development ticks only.
3. If Gemma cannot execute reliably for runtime/resource reasons, any fallback requires a durable decision based only on runtime feasibility, never holdout semantic quality.
4. Freeze the semantic model/prompt/runtime manifest and development baseline metrics.
5. Revalidate the already frozen Code/Fly artifacts without changing parameters.
6. Repeat S60 fairness with semantic pins.
7. Only after repaired gates pass may the 218 frozen holdout semantic packages run.
