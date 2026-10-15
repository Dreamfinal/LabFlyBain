# D-153 — S50 Fly-inspired-32 implementation and conformance

Date: 2026-10-15 (Asia/Bangkok)
State: S50 / FLY_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Authority: D152 owner-opened S50
Implementation commit: `4d3c217`

## Result

**Fly-inspired-32 implementation/conformance VALIDATED; official DEV plan not yet frozen.**

No official Fly DEVELOPMENT grid selection has started. No Fly winner,
comparator disposition, Code-vs-Fly benchmark or locked-data result exists.

## Frozen Fly implementation

D153 implements exactly the Protocol V1 Fly-inspired-32 tuple order/grid:

`(eta, decay_milli, beta, novelty_weight, theta)`

`{125,250} x {875,937} x {750,875} x {1,2} x {1200,2400}`

For each group, initial `h=z=0, age=256`. Every tick:
- `age1=min(256,age+1)`
- `r=max(0,x-h_old)`
- if count>0:
  `v=clip(250*min(count,4)+16*min(age1,47),0,1000)`, next age 0
- otherwise `v=0`, next age `age1`
- `h=clip(floor(decay*h_old/1000)+floor(eta*x/1000),0,4000)`
- `z=clip(floor(beta*z/1000)+r+v,0,8191)`
- score = `z + novelty_weight*v`
- request lowest-index maximum when max score >= theta, else SKIP

All 16 groups update every tick, including empty/missing ticks.

The Fly child uses the same immutable S40 causal AppContainer runner and
delimiter-safe S/R00..R15 framing; S40 Code source is unchanged.
## Exact semantic proof

D153 includes a separately authored reference implementation inside the
versioned equivalence/resource probe. It does not import FlyPolicy.

Coverage:
- 32 Fly configurations;
- 4 deterministic independent synthetic 256-tick tapes;
- 32,768 policy ticks;
- action equality at every tick;
- full h/z/age state equality at every tick.

Result: **PASS**.

S50 unit/conformance suite: **10/10 PASS**.

## Clean-worktree resource/isolation proof

The implementation was committed first at `4d3c217`, then tested from a
fresh detached clean worktree at that exact commit.

Stress probe:
- all 32 configs;
- 2 dense independent synthetic tapes;
- both AppContainer lanes;
- 128 fresh isolated children.

Results:
- max process CPU = **0.0625 s <= 0.1000 s**;
- max peak RSS = **11,014,144 bytes <= 67,108,864 bytes**;
- one-core affinity: PASS;
- input/consumed tape hash identity: PASS;
- no capabilities: PASS;
- no tape/truth file grants: PASS;
- clean worktree after probe: PASS.

A fresh real two-lane S50 smoke also passes:
- 256 actions/lane;
- identical lane action streams;
- empty tape => all SKIP;
- max CPU = **0.046875 s**;
- max RSS = **10,989,568 bytes**;
- isolation invariants PASS.
## Inherited gates and Code immutability

Fresh gates after Fly implementation:
- S50: 10/10 PASS
- S40: 12/12 PASS
- D124 frozen contract: 22/22 PASS
- S20 regression: 15/15 PASS
- S30 validator unit suite: 6/6 PASS
- committed D150 frozen-Code verifier: PASS, errors []

D152 -> D153 source scope:
- adds `src/lab002_fly_s50.py`
- adds `scripts/lab002_s50.py`
- adds S50 tests
- adds D153 probe

No `src/lab002_code_s40.py`, `scripts/lab002_s40.py` or DEVELOPMENT data
change occurs. Frozen Code config 17/frontier [9,10,17] remain immutable.

All five canonical DEVELOPMENT file hashes remain unchanged.

## Comparator implementation

S50 code implements Protocol V1 DEV-only comparator freezing:
- global weak-dominance/tie veto against all 32 frozen Code points;
- comparator candidates only from frozen Code frontier [9,10,17];
- condition A route-gap band <= 0.005 and frozen tie rules;
- condition B recall-gap band <= 0.02 and frozen tie rules;
- NOT_COMPETITIVE / NOT_MATCHED / MATCHED dispositions.

Comparator logic has unit tests for global veto and A/B selection rules.
No comparator is frozen yet because official Fly DEV outcomes have not been run.

## Exact next

Commit/push D153 evidence. Then freeze a **new precommitted S50 one-pass plan**
for exactly 32 Fly configurations x 448 DEVELOPMENT episodes = 14,336 fresh
children, pinning implementation commit `4d3c217`, D150 frozen Code result,
DEV bytes/runtime/isolation/grid/objective/tie/comparator rules and a new result
path. Only after that plan is committed/pushed may the official Fly DEV sweep
begin.
