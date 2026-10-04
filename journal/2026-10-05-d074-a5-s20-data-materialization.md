# D-074 — Reproducible A5 Protocol V1 dataset/schema, S20 only

Date: 2026-10-05, Asia/Bangkok. Base: `ec0e84e85db8287f78fe69ca8dfa465145e92cbd`.
State remains **S20 — EXPERIMENT_LOCKED**. No transition in this session.
Sole experiment `LAB-001-A5-habituation-renovelty`; protocol `A5_PROTOCOL_V1`.

## Startup and authority

The chat initially opened a projectless directory, without Git/AGENTS.md. Located
the canonical repository at `C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain`.
Read AGENTS, current_state, ROADMAP, STATE_MACHINE, LAB_CHARTER, full DECISIONS,
referenced D-073 journal/freeze manifest/exact protocol, and HANDOFF_PROTOCOL.
TopTeam fallback for the actual repo returned external paths, repo_files_created=0;
no team-control files were created in the repo. No Staff/actor transition was made.

Startup Git: clean main, latest D-073; `git fetch origin` succeeded;
main == origin/main == base, divergence 0/0. Before implementation verified the
original commit `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884`, Git blob
`606ff3c418b1dd3bcb75d3cf348ae3c38352854d`, SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`,
34,270 UTF-8/LF bytes and exact checkout equality. These pins remain unchanged.

## Implementation and boundaries

New isolated `src/labflybain/a5_v1/` package: exact wire validation, integer
normalization, fixed-bin builder, frozen SHA draws/all family recipes, evaluator
prototype/onset evidence, exclusive materialization, independent recipe/oracle
validation, source/config/schema/interpreter pins, split registry/seals and a
dev-only stored-byte accessor. CLI: verify-protocol/build/validate/compare only.
New `experiments/LAB-001-fly-characterization/a5_v1/` contains wire JSON Schema,
literal recipe metadata and usage/boundary documentation. New local attributes
pin LF bytes without modifying root attributes or old qualified dependencies.
New `tests/a5_v1/` contains focused tests and an independent allowed-prefix audit.

Each run has precisely 1024 fixed-bin payload lines; event arrivals use exact
integer microtime storage of the frozen decimal recipe. Builder sums at most 64
events, no clipping, subtracts minimum, uses exact largest remainders/tie index.
Incomplete coverage/late arrival is UNKNOWN; complete absence is SILENCE;
degenerate known exposure remains OBS. Dataset recipes retain all thirteen
families, including decreases, aliases, gaps, interference, missing and uniform
encoding. No retry, changed seed, exclusion, raw tuning or controller feedback.

Contestant files contain only exact `v,k,kind,q` bytes. Raw exposures, arrivals,
prototypes/labels, prefix evidence, family/run/split metadata and payload hash
lists are separate evaluator artifacts. Filenames/registry are orchestration
metadata, never wire fields. Future controllers must run with these files and
the generator unavailable; the dev Python accessor is not an OS sandbox.

## Measured S20 evidence

[Checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json)
pins all committed descriptors/reports, audit source/test hashes and exact external
data locations. Synthetic materialized payload/raw evidence remain external;
committed manifests allow regeneration without importing old datasets.

- 312 dev + 832 locked primary runs, plus 24 dev + 64 locked F11 jitter twins:
  **1,232 streams / 1,261,568 payload ticks**. F11 regular quality weight once;
  its twin and F13 controller quality weight zero; F05 observable repetition retained.
- Both builds pass the separate validator, which independently implements SHA
  draws/recipes/normalization and compares every raw record and exact payload byte.
  Full registry membership, per-tick/stream hashes, nuisance bounds, prototypes,
  distance/history evidence, coverage and jitter payload invariance pass.
- Independent full regeneration: **4,932 files / 582,938,427 bytes per build**,
  every file hash identical, including registry, manifests, evidence and seals.
- Registry SHA-256 `81b47e81501c44a55e2e55dfc00313ff207c7b200935c5a53a187fbfa1390ee9`;
  seal SHA-256 `cbbd89db22f0e183963b8b2304e3425dc1d76c853fb7dcec9a7a2b6b9bdd93e5`.
  Exact per-stream/per-payload pins reside in the registry and evaluator hash files.
- Independent prefix audit: all 1,261,568 prefixes, 1,080,796 unique histories;
  zero conflicting primary targets; primary transition projections match permitted
  history. Raw-loss/nuisance accounting does not create a hidden material FN.
- 9/9 focused unittest checks pass: protocol/example, remainder ties, aggregation,
  raw aliases, wire leakage/lexical rejection, silence/unknown/late bins, all-family
  recipe oracle on both namespaces, jitter, gaps/missing/unfavorable cases, invalid
  identities. Additional probes reject overwrite, hash tampering and evaluator
  fields even after stream/per-tick hashes are recomputed. Dev accessor emits 1024
  stored lines only, jitter equal, and rejects locked run 24.
- Reference CPython **3.14.4** and binary64 properties match; interpreter hash is
  pinned. Controller sqrt/arithmetic/affinity/timing/RSS are later-state checks.

Commands: CPython 3.14.4 `-m unittest discover -s tests/a5_v1 -v`;
with `src` on PYTHONPATH, `-m labflybain.a5_v1 build <build1>`, then `<build2>`;
`-m labflybain.a5_v1 compare <build1> <build2>`;
`tests/a5_v1/check_prefixes.py <build1> <new-report>`.
Exact output paths and binary/source/config pins are in checkpoint/manifest.

## Failures and interpretation limits

An external negative-probe harness initially recomputed the stream hash without
the per-payload hash file. Validator correctly rejected that stale hash before
the intended recipe comparison. Preserve original probe/source/artifacts and
failure report. A new v2 probe in new directories also updates per-payload hashes
and confirms rejection at recipe/wire comparison. Generator/validator/protocol
were unchanged; no dataset recipe failed or was replaced.

No frozen contradiction or S20 blocker found. This is constructed/sealed data,
not final S30 adjudication or controller performance. S30 still must independently
validate final labels, 128-known-OBS stable eligibility, raw/observable accounting,
split integrity, unknown history and denominator/weight rules. S20 technical
prefix checks do not complete that gate. Jitter controller outputs, silence
requests, ABSTAIN behavior and numeric/resource safety cannot be claimed yet.

No Code/Fly implementation/tuning, calibration, thresholds, controller execution,
locked outcomes, benchmark, Luna, Dedup/Novelty, angle route or A5-Engineered work.
No subagents. No comparative advantage or AL2020 reproduction claim.

## Handoff

S20 exit evidence is ready; retain S20 under this session's scope. Next authorized
state records S20 -> S30 and validates labels/splits only, before S40 Code,
S50 Fly, S60 dev conformance and S70 locked paired execution. Verify protocol and
all data/source seals first. Any contradiction stops work for versioned protocol
handling; never repair frozen choices silently. Final commit/push/Git identity
is retained externally to avoid self-reference in this committed journal.
