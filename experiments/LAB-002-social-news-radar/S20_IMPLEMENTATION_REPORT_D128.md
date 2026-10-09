# LAB-002 S20 harness isolation repair — D128

Date: 2026-10-09 (Asia/Bangkok)
Base checkpoint: `08acff8b198966efa33a0846ad7cdef8e6ac81ad`
Protocol: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` (D125 exact D124 source bytes)
State: **S20 / EXPERIMENT_LOCKED; A5 S99 archived; S30 closed.**

## Verdict

**S20 EXIT CANDIDATE**, pending fresh independent Rex/GPT review and a separate
owner decision. This checkpoint only repairs the consumer execution boundary.
It does not implement or tune Code-32 or Fly-inspired-32 and makes no policy,
quality, winner or real-news claim.

## Isolation design

`src/lab002_synthetic_s20.py::replay_two()` now accepts two scripted consumer
programs and delegates execution to `src/lab002_synthetic_isolation.py`.
For each policy and episode the trusted supervisor creates a fresh child in its
own random Windows AppContainer profile. The supervisor retains the complete
episode tape, evaluator truth and private ROUTE ledger. It writes only the
current canonical row, tick and a fresh 128-bit nonce to the child's stdin pipe;
it waits for an action carrying that nonce and tick before releasing another
row. The child cannot request a row, see quota acceptance/denial, or access the
other consumer's AppContainer storage.

The child process is created suspended and resumed only after Windows confirms
its AppContainer token, package SID, one-process job assignment and one-core
affinity. Its inherited-handle allowlist contains only stdin, stdout and stderr.
The supervisor temporarily grants the unique package SID read/execute access
to the pinned Python runtime needed to launch CPython; it grants no source,
contestant-corpus, evaluator, future-tape or parent-state paths. The package ACL
is removed and the AppContainer profile deleted when the runner closes. The
child working directory is the Python runtime. The environment is reduced to
runtime and per-profile paths, then the supervisor restores its own environment.
No AppContainer capabilities are granted, including network access.

Child CPU is measured from process launch through exit using Windows process
times. Peak process working set is read using `GetProcessMemoryInfo`; monotonic
wall time is recorded. The child is affinitized to one core and runs in a
one-process job. The supervisor terminates fail-closed when CPU exceeds 100 ms,
peak RSS exceeds 64 MiB, an action is malformed, output desynchronizes, a
response is early/extra, or the watchdog expires. The limits and scopes are not
weakened. The scripted mechanics runs are not evidence that future Code/Fly
policies meet the envelope.

## Isolation evidence

Environment: Windows 11 `10.0.26200`, CPython 3.14.4, user-mode AppContainer
creation with `CreateProcessW` and
`PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES`. The launching account's
Administrators group was deny-only in its token; no elevation, machine-wide
security change or new Windows account was used. D128 tests verify the child
token reports `TokenIsAppContainer = 1` and that the token package SID equals
the launched profile SID. They also verify affinity mask `1`.

The executable adversarial suite (`tests/synthetic_attention_d128/test_isolation.py`)
passed **7/7**:

- Absolute opens of the full contestant observation file and truth sidecar,
  an extended `\\?\` path, and a path-traversal alias were denied.
- The child did not receive parent variables containing the truth/tape paths.
- A protected sidecar handle explicitly marked inheritable by the parent was
  absent from the child handle table; attempting to use its numeric value
  failed with Windows `STATUS_INVALID_HANDLE` (`0xC0000008`). Only the three
  pipe handles were on the process handle list.
- Two different AppContainer profiles could not share one consumer's state.
  The runner cleared each profile's private local storage at episode boundaries;
  a new process started with reset state.
- An early `NEXT` output, malformed action, and out-of-range action were rejected
  before any later row could be released.
- CPU-burn and 96 MiB allocation scripts were terminated by the frozen CPU/RSS
  ceilings. Two scripts with different ROUTE/SKIP decisions received the same
  256 observation rows in the same order and retained independent eight-delivery
  quota ledgers over repeated fresh-child episodes.

## Frozen inputs and DEVELOPMENT corpus

D125's frozen source manifest still validates **10/10** exact Git blob, SHA-256
and byte-size pins against source commit
`badde387b315dae7c9f3fed7f7829582e21cb2b6`. The D124 protocol, generator
specification, plan, schema, vectors and contract tests were not edited.

`verify-dev` passed against the already-existing corpus without replacing it:

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| Contestant observations | 24,371,638 | `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0` |
| Contestant manifest | 59,516 | `92534c18f98ef6368e872e2efee2374b57231ce34342c60a5776afeed2e2d757` |
| Evaluator truth sidecar | 898,894 | `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d` |
| Evaluator manifest | 918 | `90ecce83b5c6c30dc849086a0c5d47fa9f5d4a5448d8b01071ffbb36ee4fc6c6` |

Counts remain 448 episodes, 256 ticks each, 114,688 rows; 112 positive targets,
112 paired decoys, 224 background negatives and 448 unique episode IDs. No
replacement seed, locked data, Code/Fly policy, benchmark, social content,
FlyWire dependency or A5 change was introduced.

## Pins and verification

The updated `manifests/s20-implementation/implementation-pins.json` pins the
S20 source, isolation runner, Gate 1 CLI, S20 tests and D128 adversarial tests.
It records CPython 3.14.4, Windows 11 build, AppContainer process creation,
package-SID filesystem scope, child handles/environment and zero granted
capabilities.

Fresh verification passed:

| Suite/check | Result |
|---|---:|
| S20 implementation | 13/13 |
| D128 isolation | 7/7 |
| D124 frozen contract | 22/22 |
| D122 contract | 16/16 |
| D120 contract | 9/9 |
| D118 fixtures | 3/3 |
| D108 browser mechanics | 13/13 |
| Social-radar regressions | 89/89 |
| **Total** | **172/172** |
| D125 frozen source pins | 10/10 |
| `verify-dev` | PASS; original visible/truth hashes match |

## Remaining review boundary

This is engineering evidence for this Windows AppContainer execution path. It
does not protect against a Windows kernel/AppContainer escape vulnerability or
elevated host compromise. The trusted supervisor, OS kernel and frozen corpus
remain inside the trusted boundary. A fresh independent review must inspect this
checkpoint before the owner decides S20 exit. Do not transition to S30.
