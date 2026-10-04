---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S30
state: DATA_READY
status: d075_s20_independent_audit_pass_s30_validation_pending
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-075: independent D-074 audit passed; canonical transition S20 -> S30 — DATA_READY.**
The frozen A5 Protocol V1 data implementation, protocol/runtime/source pins,
sealed registry, exact build reproducibility, payload firewall and allowed-prefix
target semantics were independently rechecked from the repository and materialized
D-074 bundles. No frozen contradiction or S20 blocker was found.

**D-074 remains the sealed S20 construction checkpoint.** It produced the
deterministic generator/schema/materialization, 312 dev/832 locked primary runs
plus 24/64 F11 jitter twins, source/config/schema/runtime pins and byte seals.
D-075 does not open controller outcomes and does not complete the S30 exit gate.

**D-073 remains the exact protocol freeze authority.** A5 Habituation/Re-novelty
is the sole active experiment/protocol. Dedup/Novelty B is planned/deferred +
unfrozen; Luna and the Code/EventGraph angle route remain paused.

After mandatory startup, read:

1. [D-075 journal](journal/2026-10-05-d075-a5-s20-independent-audit-s30-transition.md)
2. [D-074 journal](journal/2026-10-05-d074-a5-s20-data-materialization.md)
3. [D-074 data checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json)
4. [D-073 journal](journal/2026-10-05-d073-a5-protocol-v1-freeze.md)
5. [A5 Protocol V1 freeze manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)
6. [Exact frozen content](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

Exact D-072 commit `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884`, blob
`606ff3c418b1dd3bcb75d3cf348ae3c38352854d`, SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`,
34,270 UTF-8/LF bytes. D-075 independently reverified these pins without changing
the original protocol.

## Complete / incomplete / risks

- Complete S20: D-075 independently reran the 9 focused tests on CPython 3.14.4,
  revalidated sealed build1, compared build1/build2 byte-for-byte across all
  4,932 files, reran the 1,261,568-prefix consistency audit, verified critical
  registry/manifest/validation/seal/test hashes and exercised the dev-only stored
  byte accessor. S20 exit criterion is satisfied.
- Pending S30: final evaluator labels, 128-known-OBS stable-context eligibility,
  prototype distance/materiality/raw-loss accounting, UNKNOWN prefix/suffix
  rules, family/gap/twin weighting, minimum-evidence counts and dev/locked split
  integrity. Constructor evidence is not the completed S30 gate.
- Isolation caveat: the data bundle physically contains dev and locked trees.
  `dev_payloads` exposes only dev stored bytes and rejects locked identities, but
  it is not an OS sandbox. Before S40 calibration, locked streams/labels must be
  inaccessible to the calibration process. No calibration exists yet, so this is
  not an S20 blocker.
- **No controller, threshold selection, calibration, locked outcome or benchmark
  exists. AL2020 local reproduction and comparative advantage remain unproven.**
- Any contradiction with frozen V1 stops the experiment path for documented
  versioned rollback; never repair a frozen choice silently.

## Binding scope and pauses

- Main pair remains A5-Fly-AL2020-PN24-V1 vs A5-Code-Adaptive24-V1.
  A5-Engineered is not a contestant; LPLC2 v3.1 is not main A5-Fly or a third
  contestant; frozen V1 has no reference/fusion comparison.
- Luna and Code/EventGraph angle work stay paused. D-068/D-069 bundles remain
  immutable history. Supply WIP remains on
  `archive/d069-supply-scope-wip-pre-d070` / `d65216c`.
- Dedup/Novelty and other characterization arenas remain deferred planning, not
  S30 work.

## Exact next action

Perform **S30 data validation only** against the already frozen/generated data:

1. Independently derive and adjudicate final evaluator labels from allowed
   histories, including D thresholds, initial/reappearance classes,
   representation loss/ambiguity and UNKNOWN-history semantics.
2. Validate the 128-consecutive-known-OBS stable-context rule and stable
   repeat/nuisance eligibility without using controller outputs.
3. Validate dev/locked namespace and split integrity, all F01-F13 members, F09
   gap strata, F11 twin non-double-weighting, F13 denominator exclusion and
   minimum-evidence counts. Preserve unfavorable families.
4. Record an S30 validation report and evidence. Only if the S30 exit gate passes
   may the state advance to S40 Code development/freeze. Do not implement/tune
   Code or Fly in S30.

S60 later proves equivalent permitted runtime inputs/process isolation; S70 alone
opens locked paired controller execution.
