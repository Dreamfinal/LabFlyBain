# D118 synthetic Protocol V0 freeze-readiness matrix

Date: 2026-10-09 (Asia/Bangkok)
Decision: D-118
Canonical state: **S10 / LAB_READY / UNFROZEN**; A5 **S99 archived**
Purpose: package D117's five blockers for a fresh independent review; this is not a freeze decision.

| Finding | D118 correction | Evidence/artifact | Status at D118 |
|---|---|---|---|
| F1 shared input included remaining policy quota | Immutable 256-row evidence tape has no action/budget field; each policy has its own 8-token ledger | Protocol §§2,4; schema plan; static fixture and no-network tests | Static byte-parity and local-ledger contract checked; no generator/runtime exists yet |
| F2 target/sufficiency/decoy semantics underspecified | Seven numeric prefix predicates, target/non-target recipes, matched marginal rules, deadline/success/miss formulas and no-future rule | Protocol §§3,4; generator spec §§C,D,F | Design specified; generated population/leakage QA deferred to S20/S30 |
| F3 policies/quota/ticks/resources not executable | Code-32 and Fly-inspired-32 equations, state/reset bounds and 32-value grids; one action opportunity/tick; requested/denied/delivered ledger; no queue and explicit deadline; whole-process resource scopes | Protocol §§2,5,7; generator spec §E; plan | Definitions fixed for review; no controller implemented, timed, or calibrated |
| F4 A5 distinction and limited power | New task is fixed causal predicate recognition on immutable input/local quota; D092 result preserved; 112 targets per 448-episode batch quantified; paired CI/cluster bootstrap and inconclusive rule | Protocol §§1,6; plan `a5_distinction` and `uncertainty` | Statistical proposal explicit; 112 positives are directional only; no superiority inference |
| F5 lifecycle, split, source equivalence | Maps source/topic/cluster/reference/workload gates to synthetic tape/event/predicate/sidecar/route ledger; exact dev master and address mapping; two committed locked batches | `STATE_MACHINE.md` D118 amendment; protocol §§8,9; plan; generator spec | Lifecycle mapping ready for review; locked seed values remain evaluator-held and no locked tape exists |

## Freeze-review checklist

| Pin or gate | D118 candidate | Freeze status |
|---|---|---|
| Protocol, generator, machine plan | D118 versioned files | Pending independent acceptance and owner freeze |
| Encoder schema and action-independent bytes | `lab002.synthetic.obs.v1`; allowlist; same tape for both | Static fixture passes in principle; implementation hash not available until S20 |
| Target/decoy and evaluator isolation | Seven prefix-defined families; evaluator-only sidecar | Specified; implementation/isolation not yet demonstrated |
| PRNG, exact development split | SplitMix64 address algorithm; master `0x00000000D118D001`; 7x64 episodes | Specified; vectors and runtime pins pending S20 |
| Exact locked split | Two 7x64 batches, 16 positives/family each; evaluator seed master commitments A `165dc9226f34289d4e530babf34ee9ebc19d31d088b5bb66c0db179f7f0699b6`, B `01a98fb7ee8002865e611e013412163eaaa50f9a7a87b278a89f8693d79d7867` | Seed masters are in external evaluator escrow; commitments pinned. No episodes/tapes generated |
| Code/Fly mechanisms and search | 32 tuples each; fixed equations/objective | Specified; implementation/correctness pending S20/S40/S50 |
| ROUTE and resource budgets | 8/256, local ledger; CPU 100 ms/episode, child RSS 64 MiB | Definitions specified; measurement/clock validity pending S60 |
| Metrics, uncertainty, continue/kill | paired macro recall, request-deny-delivery; pinned interval/resampling rules | Specified; no outcomes exist |
| Reproducibility/no-network fixture | fairness divergence fixture and static tests | Must pass as part of D118 validation |
| A5 and rights boundaries | D092 unchanged; Workstream B rights separate; no FlyWire/social content | Preserved |
| State/lifecycle | Explicit synthetic S10 gate mapping; no transition | S10 remains canonical |

**D118 disposition:** a revised protocol package is proposed for one fresh
independent freeze-readiness review. It is not frozen. No controller calibration,
episode or locked-data generation, winner benchmark, social raw-content access,
FlyWire dependency, A5 retuning, or S20 transition occurred or is authorized
by this checkpoint. If accepted, only the owner can separately authorize freeze
and a new S20 checkpoint.
