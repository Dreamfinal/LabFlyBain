# D-076 — Independent S30 label/split validation; transition to S40 BASELINES_READY

Date: 2026-10-05, Asia/Bangkok. Base:
`c89c5a8ce06938b7f7de977becd2b51124a25176` (D-075).
Transition: **S30 — DATA_READY -> S40 — BASELINES_READY** for the sole active
experiment `LAB-001-A5-habituation-renovelty`, protocol `A5_PROTOCOL_V1`.

## Scope and state boundary

Owner authorized Rex/GPT to perform the S30 gate independently. This checkpoint
validates labels, stable-context eligibility, temporal/split integrity and minimum
evidence only. No Code/Fly contestant implementation, threshold search,
calibration, controller execution, scheduler output, locked outcome, Luna,
Dedup/Novelty or angle-route work is performed.

The D-074 sealed data remain immutable. S30 creates a separate final label
adjudication overlay and aggregate validation evidence; it does not rewrite the
sealed S20 bundle or the frozen protocol.

## Independent S30 validator

Added `tests/a5_v1/check_s30.py`, standard-library only and independent of the
generator/S20 validator/contestants/controllers. Final LF bytes:
- 24,504 bytes
- SHA-256 `945662100ab995e25f0c2606682ab4859f921847368a7e1841a8d2589c14358e`.

The validator reads only sealed stored contestant bytes plus evaluator raw/ledger
evidence and independently derives final protocol semantics:

- D is evaluated against the current **stationary regime prototype**, not hidden
  family/actor identity;
- material onset requires D >= 2;
- bounded nuisance requires D <= 0.25 from the current regime prototype;
- stable repeat/nuisance eligibility begins at the 128th consecutive known OBS
  tick in the same regime;
- material onsets reset stable context; known SILENCE breaks the consecutive OBS
  streak; known-gap reappearance is a separate class and restarts the streak;
- first UNKNOWN taints the scheduled suffix;
- F05 aliases remain repetition plus representation-loss audit, not hidden FN;
- F13 is representation-only and excluded from controller initial/material/stable
  denominators;
- raw materiality/representation flags are independently recomputed.

For transition-ledger QA, the checker also rederives each S20 transition target,
accounting class, old/new raw/q values, adjacent-tick D, raw flags and allowed
history hash. This distinguishes S20 construction evidence from S30 final
stationary-prototype adjudication. In particular, F09's S20 adjacent-tick D at
reappearance compares SILENCE zero to A; the final S30 reappearance prototype D
correctly compares pre-gap A to returning A and is **0**. This is not a protocol
change: D-074 explicitly marked final labels/stable context pending S30.

## Checker development failure retained

The first new checker run failed on F01 because Python `Counter` omitted zero
keys while the ledger stores explicit OBS/SILENCE/UNKNOWN zero counts. That was a
checker bug, not data evidence. The checker was corrected without changing
protocol/data. Subsequent QA added F09 gap-length checks, actual first-UNKNOWN
checks, source/seal pins and cross-split collision accounting. Intermediate
external v2/v3/v4 outputs are preserved. Final v5 evidence was regenerated after
normalizing the checker to repository-required LF bytes and hardening it to verify
the D-074 dataset-manifest/registry/S20-validation/seal chain before any label work.

## Final deterministic evidence

Final external artifact directory:
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\a5-s30-d076`.

Both sealed D-074 builds independently produce byte-identical final S30 outputs:

- full label overlay: **1,232 lines / 1,213,296 bytes**,
  SHA-256 `a9a6f073373d3fc28118925e120f601c59a2cda4102cd11e5a7ec1a1da9c2fac`;
- aggregate report: **10,259 bytes**,
  SHA-256 `8aa579e14c037f465c56c20ab0aaf60aeb8c71c56e6f1ae9284472198c963f19`;
- build1 and build2 label overlays are byte-identical;
- build1 and build2 reports are byte-identical;
- committed copy:
  `experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/s30-validation.json`.

The full overlay is kept external because it contains locked evaluator labels.
For S40 isolation it is split into:
- dev labels: **336 lines / 330,024 bytes**,
  SHA-256 `07cfc3084468b62df33c0fb4cd397002ef0936aaa6102312b64d3c325d0be4df`;
- locked audit-only labels: **896 lines / 883,272 bytes**,
  SHA-256 `a27995be11c762d7367b90a8c0f00770cb247031ce16291da06439c41f9913b2`.

The locked file is explicitly audit-only and must never enter S40 calibration.
The committed aggregate report is gate evidence only; locked aggregate counts may
not become optimization feedback.

## Label and minimum-evidence results

All final S30 checks pass.

Locked primary material onsets:
- F02: 128
- F03: 128
- F04: 128
- F06: 128
- F07: 128
- F10: 192
- F11: 128

Each exceeds the frozen minimum of 32.

Locked eligible stable OBS ticks:
- F01: 57,408
- F02: 41,152
- F03: 41,152
- F04: 41,152
- F05: 57,408
- F06: 41,152
- F07: 41,152
- F08: 57,408
- F09: 43,888
- F10: 41,088
- F11: 41,152
- F12: 12,534

Every required stable family exceeds the minimum 512 by a wide margin.
F13 stable/controller denominator is exactly zero as required.

F09 locked gap strata contain exactly **16 independent regular runs each** for
g = 1, 16, 64 and 256. Every reappearance has stationary-prototype D=0 and is
kept separate from material onset.

Additional unfavorable/coverage evidence:
- all primary-family ambiguous-materiality counts are 0;
- F05 locked material onsets = 0, representation-loss transitions = 128;
- F13 locked material onsets = 0, representation-loss transitions = 128 and
  controller denominator = 0;
- F08 locked stable ticks = 57,408, including 11,915 bounded-nuisance ticks and
  45,493 exact-repeat ticks;
- F12 locked known-prefix stable ticks = 12,534 and UNKNOWN_HISTORY suffix ticks
  = 44,874; no suffix is resurrected into scored known history.

## Split and collision integrity

Registry identities remain exactly:
- 312 dev + 832 locked primary runs;
- 24 dev + 64 locked F11 jitter twins.

F11 twins retain zero quality weight and exact controller-label equivalence with
their regular member. F13 is excluded from controller quality denominator.

There are 175 exact whole-stream byte collisions total. They are fully explained
by the 88 intended F11 regular/jitter equal-byte pairs plus 87 duplicate F13
all-zero degenerate streams. There are 64 cross-split exact collisions; all are
F13 representation-only streams. Cross-split non-representation collisions = 0.
Identical contestant streams with conflicting controller labels = 0.

Thus dev/locked namespace/split integrity is valid under the frozen synthetic
protocol. The representation-only F13 overlap is explicit protocol behavior, not
hidden holdout leakage.

## S30 decision

The committed report returns:
`status=PASS`, `S30_exit=DATA_QUALITY_CHECKS_PASS`.

No contradiction with frozen A5 Protocol V1 was found. Labels, temporal ordering,
stable eligibility, unfavorable representation cases, family/gap/twin weighting,
minimum evidence and dev/locked split membership pass the S30 exit gate.

Canonical state therefore transitions **S30 -> S40 — BASELINES_READY**.

## Exact S40 boundary

S40 is Code baseline work only for this A5 protocol. Luna remains paused and Fly
implementation remains prohibited until S50.

Before any Code calibration:
1. verify D-076 checkpoint, validator/report and D-074 seals;
2. construct a process/workspace that exposes only sealed **dev contestant bytes**
   and the pinned **dev labels** above;
3. make D-074 locked streams/evaluator files and the S30 locked label overlay
   inaccessible to the calibration process;
4. implement exactly frozen `A5-Code-Adaptive24-V1`, the 32 predeclared parameter
   configurations and the single dev threshold-selection cycle;
5. freeze Code source/config/selected threshold and all dev search evidence before
   any Fly or locked controller execution.

S40 must not use D-076 locked aggregate counts as tuning feedback. No S70 locked
outcome is opened in this checkpoint.
