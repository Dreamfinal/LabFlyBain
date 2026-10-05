# D-081 — S60 timing prerequisite blocked; remain BENCHMARK_READY

Date: 2026-10-05, Asia/Bangkok. Startup commit
`2ae4eca8944d44d2782b9e2d6936ff740e28030c` (D-080 PASS).

**S60 -> S70 is BLOCKED on measurement validity on the pinned local Windows
runtime. Canonical state remains S60.** No controller/resource-ceiling failure
or comparative result is inferred from this diagnostic. The final shared
controller harness has not been completed or frozen.

## Startup and immutable boundaries

Read AGENTS/current_state first, ROADMAP, STATE_MACHINE, LAB_CHARTER, DECISIONS,
HANDOFF_PROTOCOL and D-080 through D-073 journals/checkpoints, including the
literal frozen protocol. Git fetch succeeded; clean main == origin/main at the
expected startup commit. Git identity: `DESKTOP-I68MNGE\\Topkisser`,
`toptop666@gmail.com`; origin `https://github.com/Dreamfinal/LabFlyBain.git`.
TopTeam context resolved to the existing external LabFlyBain workspace. No
team-control files were created in the repository.

Independent investigator checks: 134 introducing-commit pins pass; 120 current
immutable source/config/protocol/evidence pins pass; D-078's six D-077 pins and
D-080's seven D-079 pins pass against the current checkout. Zero immutable
mismatches. Historical lifecycle pins are checked against their introducing
commits, not misreported as current lifecycle bytes.

The exact A5 Protocol V1 blob remains `606ff3c418b1dd3bcb75d3cf348ae3c38352854d`,
34,270 LF bytes, SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.
Code config21 `(0.05,0.10,0.05,0.90,0.50)` and theta
`0x1.64b1e5e797e9ap+1` remain unchanged. Fly alpha=.05/beta=.01/KC OFF and theta
`0x1.b27a5bdadee8fp-3` remain unchanged. Both remain CALIBRATION_QUALIFIED.

## Diagnostic and review

New `scripts/a5_s60/` contains a synthetic timer prerequisite broker/worker and
an independent offline raw-evidence verifier. It imports no Code/Fly controller,
generator, decoder, labels or dataset. It reuses unchanged, pinned D-079 native
AppContainer launcher/bootstrap. Only brand-new external stage ACLs change.

Each child is fresh, zero-capability, no inherited handles, one-process job,
one-core affinity mask1, reference CPython3.14.4 with `-I -S -B`. Before synthetic
work it proves native denial of locked contestant/raw/ledger directories/files
in both builds, full/locked/dev label overlays, original dev data, repository
and original result/artifact directories. All 34 probes/process return native
ACCESS_DENIED=5, plus metadata revocation, inaccessible host proof and unwritable
host release. No forbidden bytes are consumed. This proves the diagnostic
process boundary; it does not certify a future Code/Fly/S70 broker.

The first diagnostic completed five processes and independently verified
2,392,354 raw clock rows and 170 native denials. A read-only reviewer accepted the
blocking measurement evidence but requested clearer handle ownership, full
frozen runtime-catalog pinning and less ambiguous coarse-clock wording. Original
source/evidence remain under external `a5-s60-d081-timer-probe1/source-snapshot`.

Before the final diagnostic, the broker was hardened to own process handles
through one cleanup path; it validates immutable checkpoint/manifest trust roots,
both selected configs and the entire D-079-frozen runtime catalog. Worker wording
now explicitly says coarse accounting cannot resolve the 10ms p99 limit; raw
p99=0 never becomes a qualified CPU measurement. Fine/no-positive evidence cannot
certify S60. New negative tests cover rare fine samples within/across groups and invalid intervals.
The final review also pins D-074/D-076 probe-path roots and copies only
bytes checked against the original source pin. Probe2 and its source snapshot
are retained; it independently reconstructs 2,727,308 rows/170 denials.
Final review accepts probe3 source for this blocked diagnostic; final
shared controller infrastructure remains uncertified.

Final synthetic rejection tests on pinned3.14.4: **7/7 PASS**. No controller tests
or dataset replay are run after identifying this measurement blocker.

## Final measured evidence

External final stage:
`C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/a5-s60-d081-timer-probe3`.
All five fresh processes complete exit0. Their complete runtime catalogs equal
the D-079 preflight pin; this includes DLLs, Lib, DLLs extension modules and the
106,328-byte interpreter SHA-256
`7ca24f26d6e3f463419ee4f537ddd3acd312c38fe45e678cce08572f26a8bd1a`.

| PID | Empirical positive-step minimum/GCD | CPU delta > enclosing wall intervals | Native forbidden denials |
|---|---:|---:|---:|
| 11244 | 15,625,000 ns | 35 | 34 |
| 34300 | 15,625,000 ns | 38 | 34 |
| 12120 | 15,625,000 ns | 33 | 34 |
| 48528 | 15,625,000 ns | 39 | 34 |
| 18988 | 15,625,000 ns | 39 | 34 |

The independent verifier reconstructs **2,628,838 raw rows**, every histogram,
sum/p99/max, per-group monotonicity, decompressed raw hashes, launch identities
and all **170 native denials**. Verification PASS means the blocked diagnostic
evidence reconstructs; it does not mean S60 PASS.

All processes advertise `GetProcessTimes()` resolution100ns. All observed
positive deltas have minimum/GCD15.625ms; raw p99 values are zero. Each final
1,024-interval narrow-work/excluded-infrastructure group reports all zero CPU
readings despite executing arithmetic. Coarse accounting can assign CPU from
outside the enclosed operation to a short operation, or miss short work entirely.
The raw zero p99 therefore cannot establish reliable per-tick p99<=10ms. Max near
100ms is also unresolved at this granularity; no actual controller maximum is
claimed. Summed separated numeric intervals have correlated phase/quantization
error and cannot be accepted as qualified controller cost here. Five repetitions
do not restore per-tick attribution. QPC is only an enclosing diagnostic wall
clock, never a replacement CPU numerator. No timer, scheduling, batching,
amortization or protocol workaround was installed.

Primary implementation reference:
[CPython3.14.4 timemodule.c](https://github.com/python/cpython/blob/v3.14.4/Modules/timemodule.c#L1203-L1237).
It uses GetProcessTimes and reports FILETIME-unit resolution100ns; empirical
host accounting granularity is independently measured above. Also see
[Microsoft GetProcessTimes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes).

## Remaining gates and exact handoff

No S60 Code/Fly replay, recalibration, tuning, threshold choice, source/config
change or locked execution occurred. Locked contents/outcomes remain closed.
Historical D-077/D-078 and D-079/D-080 reproduction remains accepted; no fresh
S60 reproduction is claimed.

Final shared decoder/guard/clock/reset/input contract, paired byte/hash equivalence,
common scheduler conformance, deterministic controller logging, F11/SILENCE/
UNKNOWN paired replays, same-method controller RSS/state/working-storage ceilings,
warm-up/reset, per-run five-process timing wiring and S70 SHA-order recipe
implementation remain **NOT_RUN/NOT_FROZEN** in S60. Section8 requirements are
preserved, not represented as implemented. Resource limits remain unchanged;
historical memory counts are not fresh S60 measurements.

Owner's explicit timing-failure branch requires holding S60, recording the
blocker and making no silent protocol/baseline repair. No versioned rollback or
new edition is enacted by D-081. D-078/D-080 freeze acceptance is not revoked.

Exact next action: **Rex/GPT independently review D-081**, its final source/pins,
raw-evidence reconstruction and the distinction between measurement failure and
controller failure. Keep S60. Resolve reference-runtime measurement validity
under unchanged Section8 before finishing the dev-only shared harness. If no
reference environment can support the frozen method, request an explicit
versioned S10 protocol/runtime decision; do not substitute QPC/thread/cycle time,
batch updates or recalibrate. No locked controller execution is authorized by
this checkpoint or diagnostic PASS.

See the [D-081 checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d081/checkpoint.json).
The containing commit is the checkpoint identity, avoiding self-reference.
Commit/push and clean main==origin/main are verified in the external closeout.
