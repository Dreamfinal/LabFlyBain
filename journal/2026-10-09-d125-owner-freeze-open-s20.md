# D-125 — Owner-approved D124 Synthetic Protocol V1 freeze and S20 opening

Date: 2026-10-09 (Asia/Bangkok).
Experiment: LAB-002-social-news-radar.
Pre-freeze main HEAD/origin/main: badde387b315dae7c9f3fed7f7829582e21cb2b6.
Accepted independent review: 54e64a30c4aadd2601de1a5e482d2a9938810356.

## Owner approval and entry gate

The owner directly replied to the S10 Freeze approval request:
"โอเคเดินหน้าสิ" (proceed), after receiving D124's accepted
FREEZE_CANDIDATE readiness and the explanation that Freeze opens S20.
This is the distinct owner authorization required by the D124
checkpoint. The owner has NOT authorized skipping S20/S30 or running
locked comparative experiments now.

Followed AGENTS.md mandatory startup, read canonical state/roadmap,
state machine, charter, append-only decisions, D124 source/accepted
review evidence and prior A5 Protocol freeze precedent, and inspected
Git. The baseline tracked working tree was clean and fetched HEAD
equaled origin/main. Preexisting unrelated untracked assets were:
docs/, third_party/, translations/, and
journal/2026-10-06-s40-b5-technical-vr-smoke.md; preserve/exclude all.

Pre-freeze D124 artifact/current+reference SHA-256 pins: 22/22 PASS.
All seven normative frozen D124/D120 files were byte-identical
between accepted reviewer commit 54e64a3 and final baseline badde387.

## Freeze decision and changes

Created an exact-content Protocol V1 freeze manifest:
experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json

Its immutable source baseline is badde387; individual Git blob IDs,
SHA-256 and sizes are pinned for normative protocol, generator/
evaluator/mechanism spec, machine plan, schema and D124 golden
fixtures/tests plus supporting D124 readiness/rights evidence.
No D124 source/plan/equations were rewritten or retuned.
The accepted S10/V0 candidate filenames remain historical, and the
D125 freeze manifest supplies current FROZEN V1 authority.

Recorded owner D125 in DECISIONS.md (append-only), amended STATE_MACHINE,
and updated current_state/ROADMAP/LAB_CHARTER to sole-active
LAB-002 S20 / EXPERIMENT_LOCKED / Protocol V1 FROZEN.
A5 remains S99 archived. Documented the exact permitted S20 scope
and implementation handoff in S20_IMPLEMENTATION_HANDOFF_D125.md.
This is a coherent owner-freeze/state-only checkpoint.

## Fresh verification

- D124 static contract tests: 22/22 PASS.
- D122 inherited static contract tests: 16/16 PASS.
- D120 inherited static contract tests: 9/9 PASS.
- D118 inherited fixtures: 3/3 PASS.
- D108 browser mechanics: 13/13 PASS.
- Social-radar regressions with PYTHONPATH=src: 89/89 PASS.
- Total: **152/152 PASS**.
- D124 pre-freeze pinned artifacts: 22/22 PASS.
- Normative reviewed/final byte equality: 7/7 PASS.
- D125 freeze manifest file pins, D125 checkpoint pins,
  JSON validity, DECISIONS append-only, staged git diff --check,
  and remote equality must be independently verified before closeout.

No generator/encoder/evaluator/harness implementation was authored here,
no synthetic DEV or locked episodes generated, no Code/Fly policies
implemented or tuned, no benchmark, source-rights bypass, FlyWire use,
social raw post access, or A5 retuning. Freeze does not imply that any
S20 implementation test has passed yet.

## Exact next action

Open one fresh S20 implementation work block (Codex or Rex) using the
frozen D124 manifest and S20_IMPLEMENTATION_HANDOFF_D125.md.
First prove actual runtime/source-hash/PRNG/recipe/schema/byte-parity/
identity/evaluator-isolation conformance BEFORE generating an experiment
corpus. If qualified, acquire reproducible DEV only. Stop for S20 exit
review and do not advance S30 without a separate exit decision.

Workstream B social-data rights are separate/unresolved. No new
archive search, Bluesky content, or long live capture is required.
