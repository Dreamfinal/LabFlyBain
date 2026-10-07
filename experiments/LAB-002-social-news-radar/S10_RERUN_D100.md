# D-100 — fresh source rerun and bounded reference/joint audit

LAB-002 remains **S10 / LAB_READY / UNFROZEN**. D-100 records a fresh fixed
source interval before Rex review. It does not establish freeze readiness,
production quality, all-stream recall, or a newsroom benchmark. A5 remains
archived at S99.

## Source interval and selection

D-100 attempted 1 fixed 1,200-second source interval(s). The
source-only selector retained every attempt and selected `attempt-1`.
Retry-conditioned selection is False; the requested no-drop
condition was True. The pooled connected/full-wall coverage
across retained attempts is 0.9982217133146059. A no-drop result after a
retry is conditional stability evidence, not an unbiased provider-availability
estimate. The capture receipts do not prove a whole-host outage.

The selected receipt reports 101583 events, 1198.1176355999196
connected seconds over 1200.2520278000738 full-wall seconds, with full-wall
connected fraction 0.9982217133146059 and acquisition fraction
0.9983960673693809 over 1200.0424227999756 seconds.
Source availability is reported separately from clustering, reference
denominators, and label instability. Upstream completeness remains UNKNOWN;
Python handles were flushed without fsync/crash-durability evidence.

## Volume, reference scope, and clustering

The label-free scored window is 1080.0 seconds and contains
28757 declared-English distinct cards. Residual populations are
reported by receipt (41 third-party issuer-domain cards and
28716 other-English cards). Primary cards are
0; primary ROUTE story IDs are 0; primary
fragmentation is None. Empty denominators remain null.
The >=30-story plausibility result is `NOT_ESTABLISHED_FROM_SHORT_FIXED_WINDOW`. Proposals remain
merge precision >=0.90, scoped fragmentation <=0.20, and steady-state
availability >=0.99; no proposal was relaxed.

The singleton fraction is 0.9828861119183699 for the full
capture clustering scope (1200.042435 seconds; singleton
clusters 30439). This descriptive full-capture quantity is
scoped separately from the scored 1,080-second pair/reference interval and does
not establish recall or story preservation.

## Joint audit and sensitivity

The public joint summary is count/hash based. It reports primary reference
counts, scoped denominators, disagreement counts, and automated judging wall
time. Automated timing is not human judge-hours, and fresh same-model contexts
are not Rex approval. Internal label disagreement and semantic grouping are
reported separately from source availability and clustering/reference results.

The accepted finalizer judging wall time is 634.2760694
seconds. D-100 preserved 1 operationally invalid pass(es)
(1 invalid row(s), failure type(s):
['one pair row has missing/non-string reason']) with 3
retained artifact pin(s), separately timed at 275.8005555
seconds. Their receipt is `operational-invalid-passes.json` and
`quality_based_selection=false`. The total automated judging wall time including
invalid attempts is 910.0766249 seconds. The invalid pass
was preserved operational evidence and did not select quality or replace any
judgment content.

The optional all-UNCERTAIN-as-SAME sensitivity is a point estimate with an
empty-population guard: 0.8655529663685603.
The conservative weighted point estimate is
0.8413685602720745. Per-stratum counts and
population denominators are retained in the checkpoint without card text or
labels. Primary empty-population outputs remain null.

## Integrity and disposition

The source seal remained `labels_opened=false`, code/rules/tests remained the
unchanged D099 inputs. The sealed prelaunch/prejudge receipts recorded labels_opened=false before the fresh judgments.
Saved-label finalization was recomputed from exact retained inputs according to `postlabel-integrity.json`, with status `True`.
The retained prelaunch metadata snapshot contains 28/28
matching bodies with original retrieval timestamps and an unchanged fixed
2-DID roster. D099's lost-original status remains unrecovered;
later replacement bytes are not originals.

Reproduction, test, environment, source-validation, capture-selection, volume,
replay, joint, and prejudge receipts are sealed by hashes. Public artifacts
contain schemas, counts, hashes, and cohort metadata only; raw social text,
cards, hidden maps, labels, and coordination packets remain external.
The exact-input saved-label finalization receipt is `postlabel-integrity.json` with recomputation status `True` and zero reported mismatches.

The next action is a fresh Rex review after the root stages and commits this
checkpoint. Keep S10 / LAB_READY / UNFROZEN. Do not infer causality between a
disconnect and quality failure, and do not claim >=30 stories, all-stream recall,
or production quality from this bounded interval.
