# D-079 — Freeze reproducible Fly baseline; advance A5 to S60

Date: 2026-10-05 Asia/Bangkok. Base commit
`9a7f720a3e71c281aeef09bf801b7f6ad893b3bb` (D-078 independent Code review PASS).
Scope: A5-Fly-AL2020-PN24-V1 only under exact frozen A5_PROTOCOL_V1.

Mandatory startup read AGENTS/current_state/ROADMAP/STATE_MACHINE/LAB_CHARTER/
DECISIONS/HANDOFF_PROTOCOL and D-078/D-077/D-076/D-074/D-073 references plus
the literal frozen protocol. Fetch succeeded, clean main==origin/main at expected
HEAD, divergence0/0. D-077 committed evidence/source/config pins all match.
Original Code files and baseline remain immutable; no Code controller,
calibration or selection is executed. Protocol, data/labels and budgets unchanged.

New S50 harness lives in scripts/a5_s50/ with separate LF attributes, leaving
D-077's pinned scripts/.gitattributes unchanged. The Windows launcher is an exact
reuse of the reviewed D-077 AppContainer pattern, with new metadata revocation.
Every actual Fly process proved denial of both builds' locked contestant/evaluator/raw/ledger, full/locked
S30 overlays, original dev evaluator/labels, repository, other-role inputs AND
D-077 calibration/selection outputs/source. Only NEW external stage ACLs change.

Core and synthetic independent conformance are delegated to a bounded TopTeam
worker. A read-only risk reviewer audits new source/isolation/selection gates.
These are implementation/review roles, not the paused Luna contestant. Scorer
receives anonymous dev bytes only; evaluator receives pinned dev labels/mapping
and accepted hashed Fly scores only, without Code selection internals.

Before the one dev threshold cycle, source/config/tests/runtime/input pins were
frozen and actual AppContainer denials and synthetic numeric conformance passed.
Fixed alpha=.05, beta=.01, KC OFF, single 24-weight vector. No extension or second
cycle is allowed. A CALIBRATION_UNQUALIFIED result must be preserved and cannot
be repaired by tuning; user instruction requires holding/rolling back state if
calibration/safety fails. The completed record below preserves the measured result, both selected fresh
replays, numeric/resources and gate/state disposition.


## Pre-calibration corrections and final conformance

Source review found path-bearing probe metadata accessible during controller phase,
missing protocol repin, unsafe replay suffix, insufficient semantic quality proof
and a direct event-contract gap. All were corrected BEFORE any calibration.
The new trusted bootstrap runs native probes before contestant/evaluator import.
Host checks and retains raw proof outside child-readable paths, revokes probe-config
access and removes raw output; a separate read-only control directory carries the
atomic host release. Child proves native denial of metadata/raw proof and native
write denial of the release channel. Only opaque probe indices are accessible
after bootstrap. Protocol file/blob enter the freeze, are repinned on run/gates;
suffixes are safe basenames; direct Fly calls validate v/key contract.
Both full quality logs are independently reconstructed/checked, not only hashed.
Reviewer final source verdict has no remaining blocker; actual probes then pass.
Stalled cycles remain incomplete/unaccepted, with operator abort killing the job;
no invented wall-time gate, update skip, retry or resumption was added.

Reference CPython 3.14.4 synthetic suite:13/13 PASS before calibration. Includes
independent 180-digit Decimal rounding oracle (150 score/weight hex comparisons),
dedicated no-FMA arithmetic, ties-to-even, old state/left sum, strict equality,
SILENCE/UNKNOWN/reset/bounds,256 tick fresh replay/no-feedback, constant-input
weights 5/6 and response 1/6, independently rounded known-zero decay and full causal
scheduler/candidate qualification/tie tests. Conformance logs/source pins retained.
The reviewer once ran synthetic tests on nonreference 3.11; those results are not
accepted experiment evidence. Only pinned3.14.4 executions support this checkpoint.

## One completed dev cycle and immutable selection

External original cycle `C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/a5-s50-d079-cycle1`. One exclusive score cycle and one
exclusive selection only; no parameter grid or second threshold cycle.
336 streams x1024=344,064 tick calls,327,127 known updates,16,937 quarantined ticks,
2,022 SILENCE updates. All 336 stored dev payloads matched original D-074 hashes
and both sealed builds; exact D-076 dev labels (330,024 bytes) pinned.
Every actual probe/scoring/selection/replay PID has 36 native forbidden denials
plus denied metadata/raw proof reads and denied host-release writes. Scorer has
no evaluator labels/mapping/Code internals; evaluator uses dev labels/Fly scores.
The pre-selection handoff verifies exact coverage, sources, fixed alpha/beta,
score/guard/bounds and measured resource ceilings, then seals read-only transfer.
Six dev-only negative fixtures reject missing fixed config,alpha drift,CPU/RSS
ceiling breaches,truncated rows and duplicate rows without controller reruns.

M=325,105 known unquarantined OBS scores;110 unique candidates,
26 qualified. alpha=.05, beta=.01,KC OFF are immutable.
Selected theta_F=0.2121474434060144, exact hex `0x1.b27a5bdadee8fp-3`,
**CALIBRATION_QUALIFIED**. Dev macro R=1.0,
L=0.9484126984126985,Q=0.0,J=0.9828042328042329.
All material requests hit 360/360; F10 deliveries 46/72 (26 budget delivery losses),
other six material families 48/48 each. Macro L is not pooled 334/360. All stable
family false requests=0. These are Fly-only dev facts, not a comparative result.
F11 twins/F13 remain in the score pool with zero quality weight; no family dropped.

## Frozen replays, numeric/resources and exit

Selection was frozen BEFORE both fresh-process replays. Calibration score bytes
and both selected replay score files identical SHA256 `02ead86e7d8e25240be317757a5d361ada027d1b4ee026ad8e6243eb4253be98`.
Intrinsic full weights/scores SHA256 `2f42c346d80cc97e0a4976a6e54dc35e4049c6610e9850fc691d5d7328a18e76`.
Decompressed full w_before/w_after/x/r/guard/request/grant/delivery quality SHA256
`bb9addfc5757f0771813b2705ad29c0477be3090a41baad9f0be4d39de73d178` matches across replays. Timestamps and gzip
header bytes are separate. 688,128 quality rows
independently verify exact PN arithmetic/state/score hashes and scheduler semantics.
Every candidate's full causal R/L/Q/J/family objective, pool,qualification and
tie order independently matches. 24/24 jitter pairs,SILENCE requests 0,
UNKNOWN violations 0; initial recall 288/288.
Gap strata and primary requests/grants/denials are retained in reproducibility.json.
Known 1 tick reappearances hit 0/6; gaps 16/64/256 each hit 6/6. These
misses stay visible and do not change calibration labels.

Numeric violations=0 in cycle and both replays; binary64/ties/separate-operation
no-FMA and 1,005 reference sqrt checks pass. Persistent numeric state 192 bytes;
working upper bound 704 bytes (<4096/<65536). Calibration absolute peak RSS
88,608,768 bytes,idle peak 29,437,952 bytes,
incremental peak 59,170,816 bytes
(56.4296875 MiB); separate replay measurements retained.
Measured CPU p99=0ns,max=15625000ns;
numericCPU=8171875000ns,guardCPU=156250000ns,
processCPU=17390625000ns,wall=19464949600ns.
Windows process timer quantized 15.625 ms; no inference-speed or comparative cost
claim. This is S50 local evidence, not S70 five-repetition locked instrumentation.

**S50 exit PASS: Fly path reproducible and frozen**, including qualified dev
selection and numeric/resource compliance. Canonical **S50 -> S60 — BENCHMARK_READY**.
No S60 harness work or S70 locked execution occurs in this S50-only session.
All Code source/config/evidence remains byte-immutable; no Code recalibration or
controller execution. Protocol/schema/labels/metrics/budgets/gates unchanged.
No Fly extension,KC,Luna,A5-Engineered,reference/fusion,Dedup or angle work.

Exact next action: Rex/GPT independently audit D-079 checkpoint/source/runtime/
dev pins, literal PN recurrence/guards/conformance,actual two-phase isolation,
one threshold pool/all objectives/qualification/ties,frozen selection,two complete
semantic replays,numeric/resources and S50 exit. Record review before a new S60
dev-only fair-input/conformance/measurement-harness session. No recalibration and
locked controller outcomes remain closed until S70. S50 does not establish that
Fly wins Code. Historical D-074 whole-catalog audit uses immutable D-074 revision;
original bytes are unchanged and no locked historical audit was rerun.

See [checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json),
[selected Fly](../experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/selected-fly-config.json),
[reproducibility](../experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/reproducibility.json),
[guide](../experiments/LAB-001-fly-characterization/A5_FLY_S50_V1.md). Commit identity is the containing Git commit,
avoiding a self-referential hash. Final delivery verifies clean main==origin/main.
