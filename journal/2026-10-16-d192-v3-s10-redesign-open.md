# D-192 — LAB-002 returns S90 -> S10 for V3 redesign

Date: 2026-10-16 (Asia/Bangkok)
Authority: D190 + D191
Prior result: Protocol V2 INCONCLUSIVE, immutable

State:
S90 / DECISION -> S10 / LAB_READY

New active protocol status:
LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V3_DRAFT / UNFROZEN

V3 hypothesis:
- retain conservative low-ROUTE Fly primary behavior;
- add one small causal emergency/transient path based on positive surprise
  relative to internal baseline;
- fixed pre-locked arbitration;
- same common ROUTE quota;
- cooldown/refractory behavior to bound alert bursts.

Hard anti-overfit boundary:
- no literal V2 F4 evaluator rule;
- no V2 locked A/B for threshold/grid/arbitration/model selection;
- fresh DEV and fresh locked data required.

D192 is design-only. No implementation or benchmark.

Exact next: produce a V3 S10 freeze candidate with exact equations, small search
grid, fresh generator variation, metrics and numeric gates, then independent
review before S20.
