# LAB-002 S20 final reproducibility correction — D130

Date: 2026-10-09 (Asia/Bangkok)
Base: `51c1aa86b26965fa04ab7c856fa496b67a4`
Protocol: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` (D125 exact D124 source bytes)
State: **S20 / EXPERIMENT_LOCKED; A5 S99 archived; S30 closed.**

## Verdict

**D130 resolves D129 findings R2 and R3. S20 EXIT CANDIDATE for fresh independent Rex/GPT review.** This is a correction of documentary Git-blob pins and Gate 1 test fixtures only. It does not change D128's AppContainer mechanism, frozen protocol, generator/evaluator, or the accepted DEVELOPMENT corpus. S30 remains closed pending independent review and a separate owner decision.

## R2 — exact committed Git-blob pins

The historical D128 checkpoint at commit `ef313b29107a4dcf65dfef9dff8c206d6200a3d7` is preserved unchanged. A versioned erratum audits all ten D128 artifact paths using `git cat-file blob <D128-commit>:<path>` and computes SHA-256 over those returned bytes.

All 10 paths exist at the historical commit and were checked against its exact Git blob. Eight original claims match. The erratum explicitly supersedes only these two incorrect entries:

| Artifact | D128 claimed (worktree bytes) | Exact committed Git blob |
|---|---:|---|
| `experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_REPORT_D128.md` | 6,763 bytes; `3573021ea588d60b0f542aeb0bac9e61295ef4e845f72d5a5dcad3e756fc3fec` | 6,635 bytes; `a9f61aa17f55b2e54a53805463262a030e6b5f90a06aa50238e3eee05098f29b` |
| `journal/2026-10-09-d128-s20-isolation-repair.md` | 3,957 bytes; `638d96044fb959e7ee5e8b2785511eaab4ee888a4563854096f3037a29aeabb0` | 3,886 bytes; `3896634e700d88f5e821c905097c920405aab42ce593653978078d301ed76822` |

For both artifacts, normalizing CRLF to LF in the worktree bytes yields exact byte equality with the historical Git blob. The D128 checkpoint and artifacts were not edited. The erratum records each historical Git blob SHA-1, byte count and SHA-256, plus the original and corrected claims.

## R3 — corpus-independent AppContainer canaries

The two D128 adversarial tests now use trusted-parent-created temporary files containing only identifiable synthetic canary bytes. The parent verifies each canary exists and reads back the exact bytes before starting any AppContainer child. The test fixtures do not reference `data/processed/lab002_s20_dev/`.

The AppContainer probes still attempt absolute, `\?\` extended-path, traversal-alias and inheritable-parent-handle access. They pass only on explicit `PermissionError` or invalid inherited-handle failure; file-not-found is recorded as an unexpected error and cannot count as denial. The parent-created temporary directory is removed after the runner closes. No corpus data is used as a test fixture, and no D128 isolation model, capability, handle allowlist, process boundary, resource ceiling or failure behavior changed.

The actual clean-workspace proof used a separate temporary detached Git worktree at D130 source commit `1ac4d80926e02941f804ad44fd3227abaffe779c`, with no tracked or pre-existing DEV corpus. The actual `python scripts/lab002_s20.py gate1` command passed (D125 pins 10/10; S20 14/14; D128 7/7; D124 22/22). Post-Gate-1 implementation pin generation and verification passed, and its 2,247-byte file matched the exact committed blob at SHA-256 `ea358ebaf7a353016b60d31eb9147576f7f0d8fdf679bf47857fd7cf1cf0a858`. The corpus remained absent before and after; the worktree was removed. The following evidence-only commit does not change the tested source or tests. See `manifests/d130-s20-correction/clean-workspace-gate1.json`.

## Verification

Fresh CPython 3.14.4 / Windows 11 verification:

| Suite/check | Result |
|---|---:|
| S20 implementation, including D130 Git-blob EOL regression | 14/14 PASS |
| D128 AppContainer isolation with temporary canaries | 7/7 PASS |
| D124 frozen contract | 22/22 PASS |
| D122 | 16/16 PASS |
| D120 | 9/9 PASS |
| D118 | 3/3 PASS |
| D108 mechanics | 13/13 PASS |
| Social radar | 89/89 PASS |
| Existing inherited total | 172/172 PASS |
| D130 Git-blob EOL regression | 1/1 PASS |
| **Total including D130 regression** | **173/173 PASS** |
| D125 frozen source Git-blob pins | 10/10 PASS |
| Updated implementation/runtime pin | PASS; all five source files carry Git-clean byte count, SHA-256 and blob SHA-1 pins |
| Clean-workspace actual Gate 1 before corpus | PASS; see clean-workspace evidence |
| `verify-dev` | PASS; 448 episodes / 114,688 rows |
| Existing DEVELOPMENT artifact pins | 4/4 exact bytes and SHA-256 PASS |
| `git diff --check` | PASS |
| `DECISIONS.md` append-only prefix | PASS |

Existing DEVELOPMENT files remain byte-identical:

- Observations: 24,371,638 bytes, `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0`.
- Contestant manifest: 59,516 bytes, `92534c18f98ef6368e872e2efee2374b57231ce34342c60a5776afeed2e2d757`.
- Truth sidecar: 898,894 bytes, `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d`.
- Evaluator manifest: 918 bytes, `90ecce83b5c6c30dc849086a0c5d47fa9f5d4a5448d8b01071ffbb36ee4fc6c6`.

The D125 freeze manifest and frozen Protocol V1 sources were not modified. D128 production isolation source was not modified. No locked corpus, contestant policy, benchmark, social raw content, FlyWire material or A5 artifact was accessed or changed.

The implementation pin writer now derives source bytes with Git's path-aware clean filter and records each Git blob SHA-1. The new regression supplies LF and CRLF variants for one source path and requires identical cleaned bytes and blob IDs, keeping implementation pins stable across checkout EOL settings.

The implementation pin writer now derives source bytes with Git's path-aware clean filter and records each Git blob SHA-1. The new regression supplies LF and CRLF variants for one source path and requires identical cleaned bytes and blob IDs, keeping implementation pins stable across checkout EOL settings.

## Disposition and next action

**S20 EXIT CANDIDATE.** D129 R2/R3 are resolved with exact Git-blob provenance and clean-checkout Gate 1 evidence. Stop for fresh independent Rex/GPT S20 review and then the separate owner exit decision. Do not transition to S30 automatically.
