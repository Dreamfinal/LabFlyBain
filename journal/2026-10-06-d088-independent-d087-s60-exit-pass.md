# D-088 — Independent D-087 S60 exit review; PASS and open S70

Date: 2026-10-06, Asia/Bangkok. Reviewed commit:
`6efd0f494f25d1d4055c42011ce9098ebe4c724b` (D-087).
Review base before D-087:
`b60ada0c0e598972342f3e9846eca2c9fc9c49ba` (D-086).

**Decision: S60 exit PASS. Canonical state transitions S60 — BENCHMARK_READY
-> S70 — RUNNING. S70 locked execution has NOT yet begun. No locked Code/Fly
outcome was opened in this review and no winner exists.**

D-088 follows D-086's lean review rule. It answers only the three declared
questions: D-085 chronology closure, unchanged D-084 harness/verifier/conformance,
and frozen/locked-boundary integrity. No optional assurance gate is added.

## Startup and repository identity

The review fetched remote main and confirmed:
- local HEAD == origin/main ==
  `6efd0f494f25d1d4055c42011ce9098ebe4c724b`;
- working tree clean;
- D-086 -> D-087 is exactly one commit.

GitHub comparison shows D-087 changes only lifecycle documentation, the D-087
journal, and D-087 evidence manifests. No Protocol V1, Code, Fly, dataset,
label, threshold, metric, budget, or D-084 harness source file changed.

## 1. D-085 clean-start chronology — PASS

The committed passing clean-start receipt reports:
- Final2 AppContainer mapping absent;
- Final2 named profile directory absent;
- native ACL scan: 16,765 paths checked, zero Final2 SID grants, zero hits;
- 802 historical Final2 identities checked;
- zero live identity matches and zero live stage executable/command matches;
- PID reuse checked by creation time;
- replacement destination did not exist;
- cleanup_performed=false;
- the earlier failed evidence-query audit launched zero controllers.

The raw external passing receipt was independently rehashed during D-088:
- `a5-s60-d087-clean-start-02.json`: 83,499 bytes,
  SHA-256 `ff5fa7389e2ca2aa5c62b6a376730b62b5cb7911566d022d342ee84932035f7e`;
- detached pin: 597 bytes,
  SHA-256 `088835a1e4a983dc9d60fdb1e8b17176b40cea82c2b92c229026bc315ce8c8f5`.

These exactly match the committed D-087 pins.

Raw filesystem/process evidence independently reconstructs the launch ordering:
- receipt hash finalized FILETIME:
  `134357199837414908`;
- detached pin last-write FILETIME:
  `134357199837415555`;
- raw D-087 preflight creation FILETIME:
  `134357200175328396`;
- raw first line of `launches.jsonl` is Fly repetition 0 / entry 0,
  PID 25280, creation FILETIME:
  `134357200178651386`.

Therefore the strict order is independently confirmed:

`receipt hash finalized < pin persisted < preflight created < controller process 1`

Receipt-hash finalization precedes process 1 by 34.1236478 seconds. This directly
closes the D-085 chronology defect. No evidence shows a Final2 cleanup action
during the certifying D-087 controller run.

## 2. Unchanged D-084 harness / verifier / conformance — PASS

D-087 used the unchanged D-084 execution sources. D-088 independently reran the
full repository verifier against the raw D-087 corrective stage:

`a5-s60-d087-rex-review-verification.json`

Fresh D-088 verifier result:
- status PASS;
- 336 streams;
- 5 repetitions;
- 3,360 processes verified;
- 688,128 primary quality rows;
- 3,440,640 quality rows verified;
- 688,128 frozen numeric rows reconstructed;
- 142,797 native ACCESS_DENIED probes;
- 123,015 scheduler denials;
- 240 F11 twin checks;
- 20,220 SILENCE numeric updates;
- 240 UNKNOWN rows tested;
- all six accepted D-077/D-079 Code/Fly score/state/quality hashes exact;
- locked_contents_opened=false;
- timing_result=INCONCLUSIVE.

The fresh verifier file is 316,789 bytes and SHA-256
`5c239d559d49c80d8fa722e604965d76f2f3e7610b69638cd70677a8e21ad4b2`,
byte-identical to D-087's committed verifier receipt.

D-088 also reran the full CPython 3.14.4 conformance suite:
**54 tests run, 54 passed, zero failures/errors/skips**.

## 3. Frozen artifacts and locked boundary — PASS

D-086 -> D-087 modifies no frozen scientific or execution source.
Protocol V1 remains SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.

Frozen contestants remain:
- Code config 21, tuple (0.05,0.10,0.05,0.90,0.50), theta
  `0x1.64b1e5e797e9ap+1`;
- Fly alpha=.05, beta=.01, KC OFF, theta
  `0x1.b27a5bdadee8fp-3`.

No recalibration, threshold-pool rebuild, algorithm/protocol/data/metric change,
or S70 controller execution occurred in D-088. The fresh verifier again records
`locked_contents_opened=false`.

Fine CPU timing remains resolution-limited under the unchanged
`process_time_ns` method. Cost/speed interpretation remains **INCONCLUSIVE**;
this does not block S70 and cannot support a cost advantage claim.

## Independent decision

All three D-086 review questions are YES:

1. **D-085 chronology defect closed — PASS.**
2. **Existing D-084 harness/verifier/conformance requirements still pass — PASS.**
3. **Frozen inputs/controllers/metrics and locked boundary remain unchanged — PASS.**

Therefore the S60 exit gate is satisfied.

**Canonical transition: S60 — BENCHMARK_READY -> S70 — RUNNING.**

This transition authorizes the next session to execute the frozen locked
benchmark. It is not itself execution: **S70 locked execution has NOT yet begun.**
There is still no Code-vs-Fly winner.

Exact next action: start a new Codex S70 execution session. Execute only the
frozen locked Code/Fly benchmark under A5 Protocol V1, with no tuning, repair,
threshold change, new contestant, metric change, or exploratory extension.
After complete raw results/run manifests, stop and hand off for S80 analysis.
