# D-170 — Independent Protocol V2 freeze review BLOCKED on pin normalization

Date: 2026-10-15 (Asia/Bangkok)
Reviewed commit: `333273c`
State: S70 / RUNNING
Candidate protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2

## Verdict

**BLOCKED — historical evidence pins are not representation-stable across Git
checkout. Scientific V2 rules are not rejected.**

The independent D170 review confirmed:
- owner V2 authority is valid;
- allowed V2 change set is exact;
- CPU hard ceiling = 600 s;
- RSS = 64 MiB;
- frozen pair = Code9/Fly1;
- B = NOT_MATCHED;
- fresh V2 batch IDs/custody rules are correct;
- historical V1 INVALID state is preserved;
- D168 -> D169 has no src/scripts/tests/data diff;
- no V2 locked artifact exists.

The review nevertheless failed because historical artifact pin verification used
worktree bytes. Git checkout/EOL normalization makes that representation unstable.

Initial review errors:
- synthetic-attention-plan-d124.json historical pin mismatch;
- D166 failure.json historical pin mismatch.

A broader follow-up showed the correct robust rule is to pin **Git-clean blob
bytes/hash**, not checkout bytes, for all historical tracked artifacts.

## Scope

This is an evidence-normalization blocker only.

No V2 scientific rule, CPU ceiling, policy, generator, inference rule, custody
rule or one-pass rule changes.

No V2 implementation, secret, commitment, batch or locked run exists.

## Exact next

Create D171 as a versioned pin-normalization correction:
- copy D169 V2 rules unchanged;
- replace all historical tracked-artifact pins with Git-clean blob byte
  length/SHA-256 (and optionally blob SHA-1);
- define pin semantics explicitly as Git-clean committed blobs;
- independently review again before V2 activation.
