# D-170 — Independent V2 freeze review blocked on historical pin representation

Date: 2026-10-15
Reviewed commit: 333273c

Independent review found V2 authority/change-set/custody boundaries correct but
failed historical artifact pin checks.

Root cause: D169 pinned checkout/worktree bytes for tracked historical artifacts.
Git EOL normalization makes that representation non-portable.

This is not a scientific-rule blocker. No V2 implementation or locked custody
exists.

Exact next: D171 correction to Git-clean blob pin semantics for all historical
tracked artifacts, then fresh review.
