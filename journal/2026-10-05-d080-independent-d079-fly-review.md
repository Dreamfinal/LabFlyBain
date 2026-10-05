# D-080 — Independent D-079 Fly review PASS; remain S60 BENCHMARK_READY

Date: 2026-10-05, Asia/Bangkok. Reviewed commit:
`33fbd00b6f57d2f5cea7c3560f1968fda5660c9c` (D-079).
State remains **S60 — BENCHMARK_READY**. D-080 performs no new state transition,
no S60 harness work and no locked controller execution.

## Scope

Owner returned the D-079 Codex report for independent Rex/GPT review before S60.
D-080 checks the actual GitHub/local commit, unchanged frozen protocol/data/labels/
Code baseline, exact PN24 recurrence, source/runtime/input pins, AppContainer
isolation, the single Fly threshold cycle, all candidate objectives, selection,
semantic replays, numeric/resource evidence and the S50 exit gate.

No Code or Fly calibration/selection is repeated. The only controller execution in
D-080 is one new replay of the already frozen Fly tuple/theta with a new suffix.
No locked Code/Fly outcome is opened.

## Repository and remote identity

GitHub independently resolves D-079 commit
`33fbd00b6f57d2f5cea7c3560f1968fda5660c9c` with message
`feat: freeze dev-only A5 Fly baseline and advance to S60 (D079)`, and the D-079
checkpoint is retrievable from that exact remote commit.

Local startup:
- clean `main`;
- `HEAD == origin/main == 33fbd00b6f57d2f5cea7c3560f1968fda5660c9c`;
- fetch succeeds;
- divergence 0/0.

Diff from D-078 confirms D-079 changes no frozen A5 protocol, D-074 S20 evidence,
D-076 S30 evidence, D-077 Code baseline/evidence, D-078 Code review, Code source,
Code grid or S40 scripts/tests.

## Pins and immutable boundaries

All D-079 committed-evidence pins match repository bytes: zero mismatch.
All D-079 Fly/source/config/protocol pins match: zero mismatch.
All immutable D-077 Code source/config pins match: zero mismatch.

Key D-079 pins rechecked:
- checkpoint: 21,736 bytes,
  SHA-256 `712f15a9556648f898ce7047b434e26d312c5ab5c2f73d8bf3db16f19b479990`;
- selected Fly config: 431 bytes,
  SHA-256 `030a5ef49e20a0adc45eeece31adcfc2420f2f6afb9fc4b1b675b007b9c95770`;
- selection: 3,145 bytes,
  SHA-256 `cb6735f38311f4a813df58020dba57551512e286348e1bb899a37362fb16a886`;
- reproducibility: 2,556 bytes,
  SHA-256 `a9e8b86b871661e126a63554374bfd7feec63d37c81085922ed0abfade441b75`;
- Fly core: 4,691 bytes,
  SHA-256 `1bedf2b76abbdf7e61bd01953764e81ca8cc763659f755088ddb3f6e2fc1415e`.

Exact frozen protocol remains D-072 SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.

## PN24 implementation review

The D-079 `PN24` core matches frozen Protocol V1 section 3:

- exactly one 24-element binary64 persistent weight vector;
- run initialization w=+0.0, guard clear;
- alpha=0.05, beta=0.01; KC OFF;
- each known tick computes all `x_i=max(s_i-old_w_i,0)` from the complete old
  weight vector;
- x sums left-to-right channel 0..23 from +0.0;
- `r=sum(x)/240` is computed before installing any new weight;
- request iff OBS and `r > theta_F`; equality does not request;
- SILENCE never requests but performs the normal known-zero update;
- separately rounded decay, increment and addition install new weights only after
  all x values exist;
- first UNKNOWN taints the scheduled suffix and performs no numeric update;
- reset exists only by constructing the next predefined independent run;
- no FMA/reassociation/clipping/repair, pattern bank, episode cache, timer,
  recovery trigger, surprise reset, KC, family/run/seed branch or request/grant
  feedback exists.

The direct event contract also rejects wrong version/key order/extra keys and
enforces the frozen known/UNKNOWN q rules.

## Independent conformance

Fresh reference CPython 3.14.4 runs:
- Fly-specific suite: **13/13 PASS**;
- complete A5 suite including frozen Code/data tests: **27/27 PASS**.

Fly tests independently cover 180-digit Decimal per-operation rounding, old-state
semantics, ascending reduction, strict threshold equality, SILENCE/UNKNOWN/reset,
deterministic threshold-independent state, explicit no-FMA probe, constant-input
5/6 fixed point and 1/6 response, sequential known-zero recovery and fail-without-
repair numeric bounds.

D-079's original conformance artifact also pins 13/13 reference-runtime tests
before calibration with no dataset reads.

## Isolation review

D-079 uses separate scorer/evaluator zero-capability Windows AppContainers.
The stage copies only sealed dev contestant bytes and pinned dev labels into
separate role trees. Scorer does not receive evaluator labels/mapping or D-077
Code internals; evaluator receives dev labels/mapping and accepted Fly scores.

Before contestant/evaluator import, a trusted bootstrap performs native access
probes. The host verifies the raw path-bearing proof, stores it outside the child's
readable tree, revokes access to `probe-config.json`, deletes raw child proof and
then publishes a host-owned release file. The child then proves:
- probe metadata is no longer readable;
- host raw proof is not readable;
- release channel is not writable.

D-079 committed launch evidence contains six actual processes. All six have:
- exit code 0;
- zero AppContainer capabilities;
- no inherited handles;
- one-process kill-on-close job;
- single-core affinity.

All six raw host isolation proofs independently contain exactly **36 forbidden
native denials**, all `ACCESS_DENIED=5`, including both D-074 locked trees,
original evaluator/label sources, repository state, D-077 Code calibration/
selection outputs/source and the other role's inputs.

No original data/repository ACL is modified; ACL grants/revocations are confined
to the new external S50 stage.

## Single threshold cycle and selection

Committed D-079 evidence independently rederives:
- exactly one fixed Fly configuration: alpha=.05, beta=.01, KC OFF;
- M=325,105 known nonquarantined OBS dev scores;
- 110 unique frozen threshold candidates;
- 26 qualified candidates;
- exact order-statistic positions `floor(j*(M-1)/127)`.

Independent total ranking reproduces the selected threshold:
- theta = 0.2121474434060144;
- theta hex = `0x1.b27a5bdadee8fp-3`;
- `CALIBRATION_QUALIFIED`;
- R=1.0;
- L=0.9484126984126985;
- Q=0.0;
- J=0.9828042328042329.

The evaluator uses the frozen seven-family material macro and twelve-family stable
macro plus the causal 4-grants/64-tick scheduler. Fly has fixed parameters, so its
tie order ends at higher threshold exactly as required.

Unfavorable evidence remains visible:
- F10 requests 72/72 but deliveries 46/72, retaining 26 budget denials;
- F09 gap=1 reappearance requests/deliveries 0/6;
- gap 16/64/256 each 6/6;
- no family is dropped;
- F11 twin/F13 zero quality weights are preserved.

## Post-freeze semantic verification

D-080 reruns `a5_s50_verify.py` on the original cycle without tuning. It:
- rederives the complete threshold pool;
- recomputes every one of the 110 candidate objectives through an independent
  full causal scheduler;
- independently verifies selection/qualification/tie order;
- reconstructs both full replay diagnostics from sealed payloads;
- checks exact w_before/w_after/x/r/guard/request/grant/delivery semantics;
- checks all 688,128 diagnostic rows;
- checks intrinsic state hashes, jitter 24/24, SILENCE requests=0 and
  UNKNOWN violations=0.

Result: **PASS** with original state and quality hashes.

## Fresh selected replay

D-080 runs only the frozen theta with new suffix `rex-d080` through the original
D-079 AppContainer broker. No candidate construction or selection occurs.

Fresh replay:
- score file is byte-identical to original calibration/replays;
- score SHA-256
  `02ead86e7d8e25240be317757a5d361ada027d1b4ee026ad8e6243eb4253be98`;
- intrinsic state+score SHA-256
  `2f42c346d80cc97e0a4976a6e54dc35e4049c6610e9850fc691d5d7328a18e76`;
- full decompressed quality SHA-256
  `bb9addfc5757f0771813b2705ad29c0477be3090a41baad9f0be4d39de73d178`;
- recomputing the quality hash from the new gzip log matches exactly;
- numeric violations=0;
- binary64/ties-to-even/separate-operation/no-FMA preflight PASS;
- 1,005 sqrt midpoint runtime checks PASS.

The fresh PID again proves AppContainer execution, zero capabilities, no inherited
handles, one-process job, single-core affinity, 36/36 native forbidden denials,
revoked probe metadata, inaccessible host proof and unwritable release channel.

Fresh resource diagnostics:
- p99 process CPU reading 0 ns;
- maximum tick reading 15.625 ms (<100 ms);
- incremental peak RSS 59,318,272 bytes (<128 MiB).

Windows process CPU accounting is quantized at 15.625 ms. D-080 therefore accepts
reproducibility/resource compliance for S50 freeze but makes **no inference-speed,
cost-advantage or comparative Code/Fly claim**. S60/S70 retain the measurement
validity and locked timing responsibilities.

## Decision

**D-079 S50 exit is independently accepted. No blocker or frozen-protocol
contradiction was found.**

Both baselines are now frozen:
- Code: D-077, independently accepted D-078;
- Fly: D-079, independently accepted D-080.

Canonical state remains **S60 — BENCHMARK_READY**. D-080 is a review checkpoint,
not a new state transition.

Exact next action is a **new S60 dev-only session**:
1. verify D-080/D-079/D-078/D-077 and frozen protocol/data/label pins;
2. make Code and Fly consume equivalent permitted stored dev bytes through the
   final shared decoder/guard/harness contract;
3. validate request→scheduler→delivery instrumentation and deterministic quality
   logging for both frozen baselines;
4. validate timing/RSS methodology, warm-up/reset, process affinity/order and
   measurement resolution before locked execution;
5. prove locked data/outcomes remain inaccessible;
6. use dev only for S60 conformance/dry-runs; **no recalibration or parameter
   selection**;
7. transition to S70 only if equivalent permitted inputs and measurement harness
   are demonstrably ready.

Locked controller execution remains prohibited until S70. No comparative winner
is established by D-079/D-080.
