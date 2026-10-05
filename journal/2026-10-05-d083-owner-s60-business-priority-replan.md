# D-083 — Owner business-priority replan; timer resolution is non-blocking for execution

Date: 2026-10-05, Asia/Bangkok. Base commit:
`674aaf4d966f03157ae2acb69868be8ea2bdf398` (D-082 independent review).

**Owner decision:** do not let millisecond-level CPU-timer resolution stop the
A5 experiment. Preserve exact A5 Protocol V1 and its declared 10ms/tick CPU
ceiling, but apply the protocol's existing INCONCLUSIVE handling when the frozen
`process_time_ns` measurement is resolution-limited. The next work remains S60
shared-harness completion; no S70 locked execution begins in D-083.

## Why this replan exists

The business question is not whether Fly can be distinguished at single-digit
milliseconds on this Windows host. The practical question is whether a cheap
controller can operate fast enough to reduce reliance on much slower expensive
reasoning workflows while preserving useful quality.

The owner explicitly accepts seconds-class controller/full-pipeline wall time as
operationally interesting for this research direction. The owner's observation
that Luna High workflows can take very long (including hours in their current
workflow) is business context only, **not an A5 benchmark measurement or a Luna
contestant result**. Luna remains paused/out of scope for frozen A5 V1.

## Protocol boundary remains unchanged

D-083 is a planning/lifecycle clarification only. It does not modify:
- the exact frozen A5 Protocol V1 bytes;
- Code or Fly algorithms/configs/thetas;
- dataset recipe or labels;
- attention budget or scheduler semantics;
- quality metrics, resource ceilings or statistical gates;
- the frozen `process_time_ns` timing method.

The 10ms p99 and 100ms maximum remain part of the frozen protocol. If the host
clock cannot resolve the required CPU statistic reliably, retain the raw evidence
and classify that cost/resource conclusion as **INCONCLUSIVE**. Do not silently
replace the timer, batch operations, amortize a different statistic into the
declared numerator or claim a speed/cost advantage from unresolved measurements.

The protocol already requires full wall time to be reported separately. That wall
time is retained both as protocol evidence and as the practical business-scale
latency signal. A useful wall-time result does not override frozen scientific
claim gates; it is reported as operational context.

## S60 replan

Timer resolution is no longer a stop-work prerequisite before completing S60.
The actual unfinished S60 work is:

1. Final shared stored-byte input contract for Code and Fly.
2. One canonical decoder and identical known/SILENCE/UNKNOWN classification.
3. Shared reliability guard, UNKNOWN taint and reset semantics.
4. Common causal 4/64 scheduler with independent oracle tests.
5. Deterministic quality logging with controller-specific frozen diagnostics.
6. Paired dev-only byte/order/tick equivalence evidence.
7. Frozen Code and Fly output reproduction through the new shared harness.
8. Final controller-process isolation with real ACCESS_DENIED evidence.
9. Common resource accounting: structural numeric memory, idle/absolute/
   incremental RSS, numeric CPU, guard CPU, initialization and full wall time.
10. Frozen warm-up/reset/five-repetition/controller-order timing wiring.
11. F11 regular/jitter, SILENCE and UNKNOWN shared-harness conformance.
12. Repeated dev dry-run determinism and separate deterministic-quality versus
    timing records.

All of this is dev-only in S60. No locked Code/Fly outcomes may be opened before
a new independent S60 exit review accepts the harness.

## S60 exit interpretation after D-083

A coarse local CPU timer by itself does **not** fail the S60 exit and does not
force an S10 rollback. It creates an explicit resolution caveat/INCONCLUSIVE
timing result under the existing frozen rules.

S60 exit still requires the shared fair-input/conformance/measurement harness to
be implemented and independently shown ready. Once those gates pass, transition
to S70 and execute the locked paired benchmark exactly once under frozen V1.

No Code-vs-Fly winner exists. No Luna comparison result exists.
