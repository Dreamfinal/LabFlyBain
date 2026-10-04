# D-078 — Independent D-077 Code review PASS; remain S50 FLY_READY

Date: 2026-10-05, Asia/Bangkok. Reviewed commit:
`1fb9d81e273a133b555aae512edb999171e2d028` (D-077).
State remains **S50 — FLY_READY**. No state transition and no Fly implementation
in this review checkpoint.

## Scope

Owner returned the D-077 Codex report for independent Rex/GPT review before any
S50 implementation. D-078 checks the actual GitHub/local commit, unchanged frozen
protocol/data/labels, Code recurrence, dev-only isolation, all-32 search and
selection semantics, replay determinism, numeric conformance and S40 exit evidence.

No calibration/selection is repeated. No locked controller outcome is opened.
No Fly, Luna, Dedup/Novelty, EventGraph angle, A5-Engineered, LPLC2/reference or
fusion contestant work occurs.

## Repository and remote identity

GitHub connector independently resolves D-077 commit
`1fb9d81e273a133b555aae512edb999171e2d028` with message
`feat: freeze dev-only A5 Code baseline and advance to S50 (D077)`.
The remote D-077 checkpoint blob is accessible at the same commit.

Local startup:
- clean `main`;
- `HEAD == origin/main == 1fb9d81e273a133b555aae512edb999171e2d028`;
- `git fetch origin` succeeds;
- divergence 0/0.

D-077 changes no bytes under the exact frozen protocol, D-074 S20 manifest bundle
or D-076 S30 manifest bundle.

## Pin and source review

All committed-evidence pins listed by D-077 match repository bytes: zero mismatch.
All D-077 source/config pins also match: zero mismatch.

Key independently rechecked pins:
- D-077 checkpoint: 24,632 bytes,
  SHA-256 `205af80eb4fcb69e966fb9ecf1b761b9dc81584f4068b932432b11fc4949dfac`;
- selected Code config: 688 bytes,
  SHA-256 `924679e1af8e2a669402845bc98c13a7e11b325fef7b0918ae70a0aee0a77a30`;
- selection: 53,113 bytes,
  SHA-256 `91d853f7c86962a48041e25ada0ad85ed66621ba359ea4fe33fa6891c04c5d9f`;
- reproducibility: 2,442 bytes,
  SHA-256 `9fd03c3e7b06ed78a83444e6fff2665496568147bbc7b3356a8dc611feeaf98c`;
- Code core: 2,982 bytes,
  SHA-256 `5603d84a6bcce40f5cde3dea93f3b2bd4a9f51ae51ba261cb0d6152a199b5f6d`;
- Code conformance tests: 7,626 bytes,
  SHA-256 `c462f334a1e9f496d24dfd9e6311d6963c045ef7a8f85f324b6729fb54330671`.

## Exact recurrence and runtime semantics

Read the frozen protocol sections 4/6 and the D-077 Code source.

`Adaptive24` matches the frozen recurrence:
- state exactly five 24-element binary64 vectors b/f/v/P/N;
- initialization b=f=P=N=0, v=1;
- d and z use old state;
- positive and negative CUSUM use old P/N and strict frozen arithmetic order;
- score uses left-to-right channel sums of mean(abs(d))/10, mean(abs(z)),
  mean(abs(f-b))/10 and max CUSUM/8 before installing new b/f/v/P/N;
- b/f/v updates use the complete old state;
- strict request rule is OBS and score > theta; equality does not request;
- SILENCE updates using transmitted zero q but never requests;
- first UNKNOWN taints the scheduled suffix and returns ABSTAIN without numeric
  update; only a new independent controller instance resets;
- no clipping, state repair, episode cache, labels, family/seed/run branching,
  alternate encoder or feedback from requests/grants.

The code GRID exactly equals the frozen 32 Cartesian tuples. Config index 21 is
`(0.05, 0.10, 0.05, 0.90, 0.50)`.

Fresh CPython 3.14.4 focused suite rerun: **14/14 PASS**, including an independent
180-digit Decimal per-operation oracle for all 32 tuples, guard/reset/no-feedback,
strict-threshold equality, two-sided response, threshold/tie ordering, independent
causal scheduler and 1,005 exact-rational sqrt midpoint checks.

## Isolation review

The stage broker verifies D-074/D-076 pins, copies only sealed dev contestant bytes
and the pinned dev-label bytes into a new external stage, and anonymizes scorer
stream names. Scorer receives no labels, mapping, family/run/member identity or
evaluator input. Evaluator receives dev labels/mapping and transferred score files
but cannot read scorer input.

Each actual scorer/evaluator process is created as a fresh Windows AppContainer:
- zero capabilities;
- no inherited handles;
- suspended until assigned to a one-process kill-on-close job;
- affinity pinned to one core before resume;
- copied/pinned CPython 3.14.4 with `-I -S -B`;
- OS-only environment subset;
- ACL grants only under the new external stage.

D-077 committed process launch evidence shows successful isolated calibration,
selection and two selected replays. Isolation evidence records native
`ACCESS_DENIED=5` for both builds' locked contestant/evaluator trees, dev evaluator
trees, locked/full S30 label overlays, original dev labels, repository state and
other-role inputs before work.

D-078 independently executes another selected replay through the same broker.
The successful replay process reports:
- token is AppContainer;
- zero capabilities;
- no inherited handles;
- one-process job;
- affinity mask 1;
- 27/27 forbidden probes rejected with native winerror 5;
- exit code 0.

The first D-078 replay host invocation used the wrong working directory and Python
could not find the checkpoint script; no child/controller process started. It is
an invocation error in this review, not experiment evidence. The corrected
absolute-repository invocation is the replay described above.

## Search, objective and tie-order review

The evaluator implements the frozen Section 6 procedure:
- score pool contains all known, nonquarantined OBS dev scores;
- thresholds are the unique set of 0, maxscore+1 and the 128 frozen order-statistic
  positions `floor(j*(M-1)/127)`;
- quality ignores zero-weight F11 twins/F13 while the score pool retains them;
- R is the seven-family macro F02/F03/F04/F06/F07/F10/F11;
- L uses the causal first-four-requests-per-fixed-64-tick-window scheduler;
- Q is the exact twelve-family stable macro F01-F12;
- J=(R+L+1-Q)/3;
- feasible candidates require R>=0.90, L>=0.80, Q<=0.05;
- total tie order is maximum J, lower Q, higher L, higher R, higher threshold,
  then lexicographically ascending parameter tuple.

Independent re-ranking of all committed objective files finds exactly:
- 32 configs;
- M=325,105 OBS scores per config;
- 3,824 distinct threshold candidates;
- 568 qualified candidates;
- the same selected config21/threshold/objective as D-077.

Selected frozen result:
- parameters `(0.05,0.10,0.05,0.90,0.50)`;
- theta `0x1.64b1e5e797e9ap+1` = 2.786679018099517;
- `CALIBRATION_QUALIFIED`;
- R=1.0;
- L=0.9880952380952381;
- Q=0.0;
- J=0.996031746031746.

The post-freeze verifier was rerun against the original cycle and independently
rederived all 32 threshold pools, qualification/tie order, full selected scheduler,
family counts, jitter equality and SILENCE/UNKNOWN behavior: PASS.

## Fresh selected replay

D-078 runs exactly the already frozen config21/theta with new suffix
`rex-d078`; it does not rebuild candidates or select again.

Fresh output:
- selected score bytes are byte-identical to calibration;
- score SHA-256
  `7402aa842fc4872915499fcfce3f673a48bd2464a5c828a06ebe827c3ffd9c57`;
- intrinsic state+score hash
  `47bacea0c1587bd7dbfcc9f95259e03f507db31ca603b23c3f35d75035c1cb44`;
- decompressed full quality hash
  `561e6944b8aec623c796680e514e209ef2a8f8b4da859d332bf3d67ee46e7fcd`;
- recomputing that quality hash from the new gzip log gives the same value;
- numeric violations=0;
- binary64/ties-to-even/separate-operation/no-FMA checks PASS;
- 1,005 sqrt midpoint checks PASS.

Fresh resource diagnostics remain under frozen ceilings:
- p99 process CPU measurement 0 ns;
- maximum measured tick 15.625 ms (<100 ms);
- incremental peak RSS 59,932,672 bytes (<128 MiB).

The Windows process CPU clock is quantized at 15.625 ms. Therefore D-078 accepts
the S40 reproducibility/resource-freeze evidence but makes **no speed advantage**
claim. Measurement resolution and any comparative timing claim remain later
S60/S70 validity work, exactly as D-077 disclosed.

## Decision

**D-077 S40 exit is independently accepted. No blocker or frozen-protocol
contradiction was found.**

The Code baseline is reproducible and frozen. Canonical state remains
**S50 — FLY_READY**; D-078 is a review checkpoint, not another state transition.

Binding next action:
- start S50 in a **new implementation session**;
- implement only frozen `A5-Fly-AL2020-PN24-V1`;
- Code config21/theta remains immutable;
- no Code recalibration or second selection cycle;
- use dev only for the frozen Fly threshold procedure;
- no locked Code/Fly controller outcomes before S70;
- preserve Luna/Dedup/angle/A5-Engineered/LPLC2/reference/fusion pauses;
- any contradiction requires documented versioned rollback, never silent repair.
