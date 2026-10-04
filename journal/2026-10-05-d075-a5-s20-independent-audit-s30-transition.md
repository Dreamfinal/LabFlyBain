# D-075 — Independent D-074 S20 audit; transition to S30 DATA_READY

Date: 2026-10-05, Asia/Bangkok. Audited checkpoint:
`f5ddd8936dbe550b21119dd9658067ca530aec5c` (D-074).
Transition: **S20 — EXPERIMENT_LOCKED -> S30 — DATA_READY** for the sole active
experiment `LAB-001-A5-habituation-renovelty`, protocol `A5_PROTOCOL_V1`.

## Scope

Owner tasked Rex/GPT to independently verify D-074 from repository evidence rather
than accept the Codex report. This checkpoint audits only the S20 protocol/data
implementation and S20 exit gate. No Code/Fly contestant, calibration, controller,
scheduler outcome, locked benchmark, Luna, Dedup/Novelty or angle-route work was
implemented or executed.

## Startup and repository identity

Mandatory startup followed `AGENTS.md`: current state, ROADMAP, STATE_MACHINE,
LAB_CHARTER, DECISIONS and referenced D-073/D-074 protocol/checkpoint evidence were
read before any repo change.

Git verification:
- startup tree clean on `main`;
- `git fetch origin` succeeded;
- local main == origin/main == D-074
  `f5ddd8936dbe550b21119dd9658067ca530aec5c`;
- divergence 0/0;
- D-074 diff is S20 data/harness/tests/manifests plus state documentation only.
  No A5 contestant implementation or calibration code appears in the checkpoint.

## Frozen protocol identity

The authoritative D-072 protocol pin was independently rechecked:
- commit `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884` is a valid commit;
- path resolves to Git blob
  `606ff3c418b1dd3bcb75d3cf348ae3c38352854d`;
- working bytes equal the authoritative Git blob;
- 34,270 UTF-8/LF bytes;
- SHA-256
  `797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.

`py -3.14` resolves to CPython 3.14.4 at the pinned interpreter binary:
106,328 bytes, SHA-256
`7ca24f26d6e3f463419ee4f537ddd3acd312c38fe45e678cce08572f26a8bd1a`.
The ambient `python` command resolves to 3.13.13, so later commands must continue
using the explicit 3.14 runtime; the S20 implementation itself correctly rejects
runtime drift for build/validation. This is an operational caution, not a
protocol contradiction.

## Implementation audit against A5 Protocol V1

Read the complete S20 package and independent oracle. The implementation matches
the frozen data semantics examined in protocol sections 1, 2 and 5:

- exact contestant wire is canonical LF-terminated UTF-8 JSON with only
  `v,k,kind,q`, ordered exactly; strict decoding rejects extra/evaluator fields
  and noncanonical lexical forms;
- OBS normalization sums raw vectors without clipping, subtracts the minimum,
  and uses exact integer largest-remainder allocation with ascending-channel tie
  break to total 240,000,000; degenerate known input remains OBS;
- complete no-event bins are SILENCE; incomplete coverage or late arrival is
  UNKNOWN; no hold/imputation/recovery is synthesized by the builder;
- SHA namespace, permutation, tau, dev/locked run ranges and all F01-F13 recipes
  match the frozen recipe, including F03/F04 two-sided amplitude cases, F05
  encoded alias, F08 nuisance, F09 gap strata, F10 interference, F11 jitter twin,
  F12 missing suffix and F13 degenerate encoding;
- dev = 24 runs/family and locked = 64 runs/family, with only F11 receiving a
  jitter twin; F11 twin and F13 have controller quality weight zero while F05
  remains retained for observable repetition plus representation-loss audit;
- evaluator ledger retains raw/prototype/distance/history evidence separately
  from contestant bytes. UNKNOWN taints the scheduled suffix, F09 reappearance
  stays distinct, F05/F13 do not become hidden material false negatives, and
  stable-context quality denominators remain explicitly pending S30.

No retry, seed replacement, family exclusion, overwrite/resume, hidden controller
feedback or silent protocol repair path was found.

## Independent execution evidence

Using explicit CPython 3.14.4:

1. Focused unit suite rerun: **9/9 PASS**.
2. D-074 build1 revalidated from raw recipe/oracle through every stored payload:
   **PASS**, 1,232 streams, 1,144 primary runs, 88 jitter twins,
   1,261,568 payload ticks, zero permitted-payload/evaluator leaks and zero
   equal-stream primary-target conflicts.
3. Whole-file comparison build1 vs build2: **PASS**, all **4,932 files** exactly
   identical.
4. Independent prefix audit rerun: **PASS**, all 1,261,568 prefixes checked,
   1,080,796 unique histories, zero conflicting primary targets and primary
   transition projection PASS.
5. Dev accessor probe: 1,024 stored lines, return type bytes, wire keys exactly
   `v,k,kind,q`; F11 regular/jitter payloads byte-identical. Attempting dev run
   24 is rejected with `ValueError("development identity only")`.

Critical committed provenance hashes independently match the D-074 checkpoint:
- split registry:
  `81b47e81501c44a55e2e55dfc00313ff207c7b200935c5a53a187fbfa1390ee9`;
- dataset manifest:
  `546e06e0d0e3152cdcbc2c910fbbcf217aa301463adbd7078cb4405a4d24b912`;
- S20 validation:
  `ff35afa8b25022c30889c98b2bcceab96a30d8100df4e7784fd0009490e1d384`;
- seal:
  `cbbd89db22f0e183963b8b2304e3425dc1d76c853fb7dcec9a7a2b6b9bdd93e5`;
- `tests/a5_v1/test_data.py`:
  `7bbd980b7bc7ba282d7a56907320912586c0d7a133d203ea225f4b799c287d6e`;
- `tests/a5_v1/check_prefixes.py`:
  `d062c63bf63571ea101c0712e68aee385391374686f251fa7b0881f61b71982c`.

Both external negative-audit source files also exist at the checkpointed paths
with their pinned SHA-256 values
`5f501153a5ef9501a21146c8ba820097645938dd442500470d43cbda64992e67`
and
`feefb52a2fbc12d67112d6e16f381acf9417165f69b6bf2c12567c0480db2d45`.

## Isolation interpretation

The S20 data-stage boundary is adequate for state transition: contestant stream
files contain only permitted wire bytes, evaluator artifacts live in separate
paths, and the provided dev accessor cannot request the locked namespace.

This is **not** yet proof of OS/process isolation. The sealed external bundle
physically contains both dev and locked trees, and the Python accessor is not a
security sandbox. Before any S40 calibration process is allowed, the later
harness/conformance work must make locked streams/labels inaccessible to that
process. No calibration exists now, so this is a future gate rather than an S20
blocker.

## Decision and state transition

No frozen-protocol contradiction or S20 blocker was found. The S20 exit gate in
`STATE_MACHINE.md` is **reproducible dataset/schema available**; the independent
evidence above satisfies it.

Canonical state therefore transitions **S20 -> S30 — DATA_READY**. This does not
assert that the S30 exit gate is complete. Final evaluator-label adjudication,
128-known-OBS stable-context eligibility, prototype distance/materiality and raw
loss accounting, UNKNOWN prefix/suffix handling, family/gap/twin weighting and
dev/locked split integrity remain S30 work.

No contestant implementation/tuning is authorized until S30 passes. Any S30
contradiction with frozen A5 Protocol V1 stops the path for documented versioned
rollback; frozen choices must not be silently repaired.
