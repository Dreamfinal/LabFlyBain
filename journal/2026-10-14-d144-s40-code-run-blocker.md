# D-144 — S40 official Code-32 run blocker work log

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY

The committed D143 run plan verified successfully from HEAD `72b60ab`.
The official Code-32 one-pass DEV process then started.

It failed before configuration 0 completed with
`CHILD_EXTRA_OR_EARLY_RESPONSE`. No configuration summary line was printed
and `code32-dev-result.json` was not created.

Diagnosis of the inherited S20 action framing:
- child ROUTE payload is `b"R" + bytes((group,))`;
- response record terminator is LF;
- group 10 is raw byte `0x0A` = LF;
- parent stops at that embedded LF and sees the final LF as extra output.

Thus the first Code policy request to group 10 triggers the fail-closed parser.

No winner, frontier or aggregate config metric was produced. No Fly or locked
data was used. Tracked Git state remained clean.

D143 will not be rerun. Exact next is a versioned S40-local action transport
repair with exhaustive group 0..15 tests and a new precommitted one-pass plan.
