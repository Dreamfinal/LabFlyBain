# D-191 — S90 decision: redesign LAB-002 as a new protocol

Date: 2026-10-16 (Asia/Bangkok)
State: S90 / DECISION
Authority: D190

Decision: **REDESIGN_AS_NEW_PROTOCOL**.

Do not pilot V2 as-is:
- Fly1 cuts pooled ROUTE by 50.4808% vs Code;
- but loses 14.2857 pp recall;
- F4 is Code 32/32 vs Fly1 0/32;
- A fails, B is NOT_MATCHED, result is INCONCLUSIVE.

Do not stop Fly research:
- six of seven pooled family recall differences are zero;
- the failure is localized to sudden-change behavior;
- DEV Fly18 F4=15/16 is hypothesis-generating evidence that the broader Fly
  mechanism can respond to sudden change, but it is not permission to retune V2.

New direction:
- conservative low-ROUTE Fly path;
- separate fast emergency/transient path;
- fixed pre-locked arbitration;
- fresh DEV and locked data;
- V2 locked data forbidden for tuning;
- no literal F4-rule hardcoding;
- success must preserve substantial workload reduction while recovering
  sudden-change recall.

Exact next: commit/push D191, then separately return S90 -> S10 for unfrozen V3
design. No V3 implementation before S10 freeze.
