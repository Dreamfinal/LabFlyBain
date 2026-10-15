# D-187 — Independent D186 S80 analysis review blocker

Reviewed exact D186 commit:
`d96938c1816621630baf78e0cc843735798ec9cd`

Fresh detached review worktree is clean. Reviewer is stdlib-only and does not
import D186 analyzer.

Scientific recomputation matches D186:
- scientific_errors=[]
- pooled Fly-Code recall = -1/7
- 95% CI = [-1/7,-1/7]
- F4 guard failure
- A=false, B=NOT_MATCHED
- CODE_DOMINATES=false
- continuation disposition=INCONCLUSIVE

Blocker:
- D186 pinned analysis SHA 050c9d...5079c
- committed Git blob/canonical LF JSON SHA = 050c9d...5079c
- fresh Windows checkout bytes SHA = 65152c...b64e5
- cause: checkout EOL representation was not pinned.

Verdict: **FAIL_D186_S80_ANALYSIS_REVIEW** on artifact reproducibility only.

Exact next: narrow EOL/pin correction; no scientific recomputation or change.
