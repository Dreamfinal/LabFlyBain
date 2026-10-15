# D-188 — D186 S80 analysis EOL byte-pin correction

Date: 2026-10-15 (Asia/Bangkok)
State: S80 / ANALYZING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Predecessor: D187 independent-review blocker

## Scope

D187 found one artifact reproducibility defect: D186 analysis.json was hashed
as LF bytes, but no checkout-EOL rule covered that file, so a fresh Windows
worktree converted it to CRLF and produced a different raw-file SHA.

D188 changes only checkout-byte authority for that exact D186 analysis file.

Added .gitattributes rule:

experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/analysis.json text eol=lf

## Scientific immutability

D188 does not change:
- D186 analysis JSON semantic content;
- D180/D181/D183/D184 sealed inputs;
- Code9/Fly1 actions;
- any recall/route/bootstrap/family value;
- condition A/B status;
- continuation disposition.

The D186 analysis content remains:
- pooled Code recall 113/224;
- pooled Fly recall 81/224;
- Fly-minus-Code = -1/7;
- 95% CI = [-1/7,-1/7];
- F4 guard failure;
- A fails;
- B = NOT_MATCHED;
- disposition = INCONCLUSIVE.

## Corrected byte contract

With the new attribute in the working tree:
- text = set;
- eol = lf;
- D186 analysis raw SHA =
  050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c.

This is the same SHA already recorded by D186 for its canonical LF bytes and Git
blob. D188 therefore does not replace the analysis content or result hash; it
makes fresh checkout bytes conform to that existing pin.

## Boundary

D188 is a reproducibility correction only. It does not accept S80 exit by itself.

Exact next: commit/push D188, then perform a fresh independent review from the
exact corrected commit in a new detached clean worktree. S90 remains closed.
