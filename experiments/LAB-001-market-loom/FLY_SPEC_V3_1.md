# LAB-001 Protocol v3.1 — FLY-BIO Implementation Freeze

## Status

Frozen in S50 before Fly parameter tuning or holdout inspection.

Topology manifest:
- `experiments/LAB-001-market-loom/manifests/flywire-v783-lplc2-gf.json`
- SHA-256: `551dfb3d91a861afbbf795e699b22e25cae9f4aaec1cbf9675418dc06a0ae7ab`

## Biological constraint

The path is an LPLC2 -> DNp01 / Giant Fiber abstraction.

Pinned FlyWire FAFB v783 evidence:
- 210 LPLC2 neurons in the source annotation;
- 127 LPLC2 neurons connect directly to DNp01;
- 127 direct LPLC2→DNp01 edges;
- 1,177 direct signed synapses;
- every direct edge is excitatory in the signed v783 connectome;
- DNp01 target A: 495 synapses = 0.4205607476635514;
- DNp01 target B: 682 synapses = 0.5794392523364486.

The market feature projection is an engineering interface. Market features are not claimed to correspond to individual visual receptive fields.

## Frozen market-to-circuit projection

Scaled six-feature input `f`:

- activity arm = ReLU(f0) + 0.5 * ReLU(f1)
- growth arm = ReLU(f2)
- acceleration arm = ReLU(f3)
- source-spread arm = ReLU(f4) + ReLU(f5)

Opponent/inhibitory drive:
- contraction = ReLU(-f2) + 0.5 * ReLU(-f3) + ReLU(-f5)

Four-arm excitatory drive:
- arm_mean = mean(activity, growth, acceleration, source-spread)

LPLC2 population activation:
- `lplc2 = ReLU(global_excitatory_gain * arm_mean - global_inhibitory_gain * contraction)`

Real GF integration:
- `gf_a = lplc2 * 495`
- `gf_b = lplc2 * 682`
- `gf_population = sqrt(gf_a^2 + gf_b^2) / 1177`

Divisive normalization:
- `drive = gf_population / (normalization_constant + gf_population)`

State:
- one state per issuer, same global parameters for every issuer;
- `state_t = state_decay * state_(t-1) + drive_t`

Output:
- ROUTE if current tick is active and state >= route_threshold;
- WATCH if state >= watch_threshold;
- otherwise IGNORE.

WATCH does not invoke the downstream LLM.

## Tuning boundary

Allowed global tuning only:
- global_excitatory_gain;
- global_inhibitory_gain;
- state_decay;
- normalization_constant;
- route_threshold.

After the ROUTE operating point is selected:
- `watch_threshold = 0.5 * route_threshold`.

No per-issuer parameters.
No topology/edge learning.
No feature projection learning.
No holdout access during tuning.

## Frozen tuning grid

- excitatory gain: 0.5, 1.0, 2.0, 4.0
- inhibitory gain: 0.0, 0.5, 1.0, 2.0
- state decay: 0.0, 0.25, 0.5, 0.75, 0.9
- normalization constant: 0.25, 0.5, 1.0, 2.0
- route threshold: 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0

Selection on tuning:
1. highest reference-story recall;
2. lower route fraction;
3. higher WRITE-story recall;
4. earlier median first-route offset;
5. lower measured p95 decision latency.

Holdout remains unopened until S70.
