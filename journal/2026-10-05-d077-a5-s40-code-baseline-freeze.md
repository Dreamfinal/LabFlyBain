# D-077 — Freeze reproducible S40 Code baseline; advance A5 to S50

Date: 2026-10-05 Asia/Bangkok. Base commit 24611fd093bc773b8caca20e57a6c5670151c5b4.
Scope: exact A5-Code-Adaptive24-V1 under frozen A5_PROTOCOL_V1, dev only.
No Fly implementation, locked controller output, Luna contestant, Dedup/Novelty,
angle route, extra contestant, protocol/label/metric/budget change or second tuning.

## Startup and pins

Read AGENTS.md, current_state.md first, ROADMAP.md, STATE_MACHINE.md,
LAB_CHARTER.md, DECISIONS.md, HANDOFF_PROTOCOL.md and D-076/D-075/D-074/D-073
references plus exact frozen protocol. Git fetch succeeded; startup clean main
== origin/main == expected HEAD 24611fd093bc773b8caca20e57a6c5670151c5b4,
divergence0/0, origin https://github.com/Dreamfinal/LabFlyBain.git.

Verified original D-072 protocol commit/blob/SHA256/34270 LF bytes; D-074 committed
descriptors/audit/source/config/schema/runtime pins and both external build
metadata seals; D-076 checkpoint/validator/report and exact dev-label path/hash.
All336 dev payloads match their sealed hashes and each other across both builds.
No locked stream/raw/ledger/label contents were opened by this session.

## Isolation and pre-calibration conformance

Windows AppContainer zero capabilities, no inherited handles, one active process
in a kill-on-close job; child is suspended then pinned to CPU affinity mask1 before
execution. Only NEW external stage ACLs are changed. A copied/pinned CPython3.14.4
runtime is used with -I -S -B and OS-only path environment. Container profiles are
removed after processes exit. Separate scorer (anonymously numbered stored dev
payloads, no labels/identities) and evaluator (pinned dev labels/mapping/dev scores)
read-only inputs, each with its own writable output directory.

Both real roles and every actual calibration/selection/replay process verify an
AppContainer token, native CreateFileW ACCESS_DENIED5 and directory-enumeration
denial for original locked/raw/ledger/label/full-overlay paths, both builds,
original dev evaluator/labels, repo state and the other role input directory.
Readable/unwritable staged positive controls pass. Forbidden probes read no bytes.
See A5_CODE_S40_V1.md and external preflight/isolation/launch evidence.

Core has exactly old-state b/f/v/P/N recurrence, binary64 sqrt/separate operations,
left-to-right means, strict OBS c>theta, no SILENCE request, UNKNOWN suffix
quarantine, scheduled reset only, no clipping/FMA/history/cache/family/ID logic.
14/14 focused tests pass: 32-config per-operation Decimal oracle (352 score and
42240 state-scalar comparisons), guard/reset/no-feedback, threshold equality,
two-sided change, frozen positions/tie-break and independent causal scheduler.
1005 exact-rational sqrt midpoint checks and binary64/ties/no-FMA probes pass.

## Failures and independent risk review retained

Before calibration, first native launch failed203 because the minimal environment
lacked LOCALAPPDATA needed to locate the container profile; no scorer ran. The
next probe ran but its harness expected Python winerror5 while CRT reported
errno13. Replaced forbidden opens with native CreateFileW to record actual5;
new probe-v2 passed. Original failed stage/error retained externally.
The first synthetic test incorrectly demanded negative CUSUM after an insufficient
baseline; corrected the test precondition to establish a200-tick baseline. Core
recurrence never changed. No protocol/data/algorithm repair was needed.

Static TopTeam risk reviewer identified missing explicit score transfer, exact
manifest/grid coverage and resource acceptance checks. Added separate required
pre-selection a5_s40_handoff.py and post-freeze a5_s40_verify.py without touching
any running calibration source or restarting it. Gates themselves were frozen
before selection to SHA256/bytes/stored Git blobs, recorded in
acceptance-source-freeze.json; trusted invocations verify blobs before import.
Reviewer final verdict: no material remaining finding under that invocation,
ready for bounded S40 handoff. This is source/security review, not the paused
Luna contestant or independent Rex/GPT checkpoint approval.
Five preserved dev-only negative fixtures reject truncated/duplicated manifests,
31-config grid, CPU p99 ceiling breach and RSS breach. No calibration was rerun.
Stalled execution has no invented wall-time cutoff; it remains incomplete and
cannot enter accepted selection. Completed cycles are rejected before transfer
if any declared measured ceiling fails.

## Completed single dev cycle and selection

Original external stage: `C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/a5-s40-d077-cycle1`. One score cycle and one selection;
exclusive markers retained. All 32 frozen tuples x 336 dev streams x 1,024 ticks:
11,010,048 tick calls, 10,468,064 known updates, zero numeric violations. The
handoff gate checked 10,752 complete score rows and exact source/manifest/grid,
then transferred only hashed dev scores to the isolated evaluator.

Each config's candidate pool uses M=325,105 known, unquarantined OBS scores.
There are 3,824 distinct candidates across all configs, 568 qualified. All 32
score-file pins, all threshold positions/objectives/per-family denominators and
qualification counts are retained in the committed manifest bundle. Zero-weight
F11 twins/F13 remain in the frozen score pool but not quality denominators.

Selected config21, parameter order `(lambda_b, lambda_f, lambda_v, rho, kappa)`:
**(0.05, 0.10, 0.05, 0.90, 0.50)**. Threshold **2.786679018099517**, exact binary64
**`0x1.64b1e5e797e9ap+1`**. Status **CALIBRATION_QUALIFIED**.
Dev macro R=1.0, L=0.9880952380952381, Q=0.0, J=0.996031746031746.
The six F10 deadline delivery losses are budget denials: F10 72/72 onset requests
and 66/72 deliveries. Each other material family has 48/48 requests and deliveries.
All twelve stable families have zero false requests. L is the seven-family macro,
not pooled 354/360. Qualification and every frozen tie breaker independently match.

## Reproducibility, numeric safety and resources

Two fresh AppContainer replays use exactly the selected tuple/threshold, with no
new search. Both 336-row score outputs are byte-identical to calibration:
SHA-256 `7402aa842fc4872915499fcfce3f673a48bd2464a5c828a06ebe827c3ffd9c57`.
All intrinsic states/scores hash `47bacea0c1587bd7dbfcc9f95259e03f507db31ca603b23c3f35d75035c1cb44`.
Full per-tick before/after state/guard/score/request/grant/delivery quality trace
hash `561e6944b8aec623c796680e514e209ef2a8f8b4da859d332bf3d67ee46e7fcd` matches after decompression;
timing and gzip header bytes are not part of quality equality.
Independent full causal scheduler reproduces selected R/L/Q/J/family counts.
24/24 jitter twin checks pass, SILENCE requests=0, UNKNOWN compliance violations=0.
Initial recall 288/288;
primary dev requests=4471, grants=2382,
denials=2089. Gap-stratum diagnostics are retained separately
and do not modify the main objective or selected baseline.

CPython 3.14.4 binary64/ties-to-even/separate operations/no-FMA and 1,005 exact
rational sqrt midpoint checks pass. All32 and both replays have zero numeric
violations. Persistent numeric storage=960 bytes, working upper bound=1,280 bytes.
Calibration maximum incremental peak RSS=69.37890625 MiB (<128 MiB).
All measured CPU p99 values=0 ns, max tick=15.625 ms (<100 ms); Windows process CPU
accounting is quantized at 15.625 ms here. These local S40 diagnostics satisfy the
declared measured gate but do not establish inference speed or comparative
resource advantage. They are not the S70 five-repetition locked measurements.
Calibration wall=1,406.3850167 seconds, process CPU=1,109.0625 seconds.
Separate replay measurements and source/runtime/input pins are committed.

The original D-074 checker enumerates its implementation catalog using flat file
globs. Adding the genuine S40 core/grid extends that catalog. Historical whole
catalog reproduction must use immutable D-074 commit
f5ddd8936dbe550b21119dd9658067ca530aec5c; original D-074 files/bytes are unchanged.
S40 verifies that exact pinned original file set, not a silently edited D-074 seal.
No historical locked-content audit was rerun in this session.

## Exit, scope and independent handoff

**S40 exit PASS: Code baseline reproducible and frozen.** Record canonical
**S40 -> S50 — FLY_READY** for sole A5_PROTOCOL_V1. Fly remains unimplemented in
this S40-only session. Locked Code outcomes were neither read nor run. Luna,
A5-Engineered/reference/fusion, Dedup and angle work remain paused/out of scope.
No protocol, payload, schema, label, metric, budget or gate was changed.

Read [checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/checkpoint.json),
[selected config](../experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/selected-code-config.json),
[selection](../experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/selection.json),
[reproducibility](../experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/reproducibility.json) and
[implementation/reproduction guide](../experiments/LAB-001-fly-characterization/A5_CODE_S40_V1.md).
The checkpoint pins committed summaries plus external complete score/quality logs,
runtime, data/label sources, actual isolation/launch evidence and retained failures.

Exact next action: Rex/GPT independently audit D-077 from the checkpoint and
unchanged D-073/D-074/D-076 pins: old-state recurrence/operation order/guards,
dev-only AppContainer denial probes, all32 grid and threshold/objective/tie order,
frozen selection, replay equality, numeric/resources and the exit transition.
Use selected-baseline replay with a NEW suffix only if needed; do not repeat
calibration/selection or open locked outcomes. Record review before a separate
S50 Fly implementation session. Locked controller outcomes stay closed until S70.

Commit identity is the Git commit containing this journal/checkpoint, avoiding a
self-referential hash. Final delivery verifies clean main == origin/main.
