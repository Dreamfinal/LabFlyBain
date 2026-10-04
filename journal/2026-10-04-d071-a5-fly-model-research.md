# D-071 — A5-Fly executable-model research proposal

Date: 2026-10-04 (Asia/Bangkok). State: **S10 — LAB_READY**.
Base commit: `277af43b09bd80038d89e3e0dfac163f9008a631`.

## Intent and authorized scope

Owner requested research/protocol work after A5 revision R2. Find an independently
justified Drosophila habituation/recovery/re-novelty model, separate biological,
published dynamics and engineering evidence, assess shared SensoryEventV1 and
reproducibility, then record a coherent proposal. No implementation, contestant
edits, harness, benchmark, state transition, angle work or Luna invocation.

## Startup and repository truth

The projectless chat directory contained only work/outputs, not a checkout.
Located canonical `C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain`
and read AGENTS/current_state, ROADMAP, STATE_MACHINE, LAB_CHARTER, DECISIONS,
D-070 journal, Characterization/Dedup plans and HANDOFF_PROTOCOL.
Startup Git: clean main at the base commit. `git fetch origin` succeeded;
HEAD/origin/main divergence was 0/0. No archive branch was resumed.

TopTeam context helper resolved canonical external workspace/memory. Relevant R2
memory was read as handoff context; repository and current owner instructions
govern this work. No team-control files were created in the repository.

## Coherent outcome

Outcome A is proposed, not adopted: `A5-Fly-AL2020`, the 2020 published
antennal-lobe negative-image reduced model. It has an explicit plasticity and
recovery law plus inspectable author source. The exact proposed edition,
alternative candidates, primary references, attribution boundaries, fairness,
source caveats and remaining freeze gates are in
[A5_FLY_CONTESTANT_RESEARCH_V1.md](../experiments/LAB-001-fly-characterization/A5_FLY_CONTESTANT_RESEARCH_V1.md).

Eligibility does not imply actual connectome dynamics, validated biological
parameters, successful local reproduction, newsroom semantic novelty, or an A5
win. The proposal explicitly leaves owner contestant-meaning adoption and all
protocol freeze gates unresolved. If reduced-model meaning is unacceptable,
park A5 and design A2 with the current controller; do not force an A5 mechanism.

## Evidence-producing work and limitations

- Browsed original research and author material across AL habituation, mushroom
  body novelty, Giant Fiber biology/latency models and a 2026 scalar jump model.
  Read the 2020 main paper and statically inspected its two-file author tree.
- Inspected existing v3.1 spec/source/topology/freeze JSON without importing or
  running modules. Confirmed `state_decay=0.0` and the 495/682 GF reduction.
- Inspected upstream commit
  `daf4cc9a02d87d4293ccb2a77cdaf85b328325dd`. The paper equations can support a
  bounded independent implementation later, but the original notebook has an
  absent CSV, unpinned dependencies, threshold/helper caveats and no declared
  source license in the inspected tree. No source copying into the lab repo.
- PDF/source downloads, GitHub API metadata, hashes and static analysis are
  research/provenance work only. No biological or contestant simulation ran.
- Several PMC/publisher opens returned bot challenges; accessible main-paper
  author copies/indexed primary text were used. Supplemental recovery figures
  were not independently inspected or reproduced. No exhaustiveness claim.

External source snapshots are in canonical workspace
`artifacts/a5-fly-research-d071/`; their hashes are in the proposal.
Existing reference hashes at startup:

| File | SHA-256 |
|---|---|
| src/labflybain/fly_bio_v3_1.py | `7e41d2e01d69045de13b9a1cbb1b47298af178e7f6de4ba8be95be8140c37fde` |
| FLY_SPEC_V3_1.md | `34d270d2a3f0e0a356654fdf9fe8805f9804d029761d7f79b2b7d6a3f5a6bad0` |
| flywire-v783-lplc2-gf.json | `551dfb3d91a861afbbf795e699b22e25cae9f4aaec1cbf9675418dc06a0ae7ab` |
| historical-core-v3-1-fly-freeze.json | `6fd09918a5ede81d14c278e4abe895afa4af5e66eba9894f2d4a2de3b559b19d` |

## Files and checks

Only this journal, the proposal, append-only DECISIONS entry and current_state
handoff are changed. No source/config/data/test/result files are authorized.
Completion checks passed: documentation diff/whitespace inspection, all local
Markdown links in the four changed docs resolve, DECISIONS preserves its entire
prior text as a prefix, S10/approval boundaries remain explicit, and the four
reference hashes above are unchanged. The changed-file allowlist contains only
the four documentation files. Audit: external
`artifacts/a5-fly-research-d071/documentation-audit.json`.
No test suite or benchmark ran for this research checkpoint.

## Exact next action

Owner reviews the concrete model meaning and engineering boundary. Continue
protocol work to freeze shared schema/clock, model edition, readout, Code,
budgets, labels/splits and numerical gates. Keep S10 and no execution until that
approval/freeze. A5-Engineered remains separate; existing LPLC2 is optional
reference only; Code/EventGraph angle route and Luna stay paused.
