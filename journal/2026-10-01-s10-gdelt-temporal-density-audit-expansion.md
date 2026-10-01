# 2026-10-01 — S10 GDELT temporal-density and org-only audit expansion

## Scope

This work block continues LAB-001 in `S10 — LAB_READY / redesign_required`.

It does **not**:
- benchmark Classical Code, LLM, Fly-Bio, Fly-inspired, or any hybrid;
- train or tune a detector;
- calculate Recall, NTAR, latency, quality, or cost;
- inspect holdout model performance;
- change D-013 or D-014;
- pin GDELT;
- authorize protocol v1.1 or S20.

The work executes the recorded S10 next action:
1. broaden temporal density sampling beyond the prior 15:00-16:45 UTC window;
2. enlarge the deterministic organization-only manual diagnostic;
3. decide whether the unchanged GDELT/current-universe architecture is defensible enough to pin.

## Repository start

Startup sequence confirmed:
- state: `S10 — LAB_READY`;
- status: `redesign_required`;
- starting commit: `164fccd — record GDELT issuer association evidence`;
- local `main` matched fetched `origin/main`;
- working tree was clean before this work block.

Protocol v1.0 remains audit reference only.

## Reproducible probe utility

Added:
- `src/labflybain/gdelt_probe.py`
- `tests/test_gdelt_probe.py`

The utility freezes the candidate rules already recorded by D-013/D-014:
- 15-minute GDELT observation timestamp is the causal candidate clock;
- association means issuer-mention candidate, not primary topic;
- exact normalized legal/major-brand `V2Organizations` aliases;
- guarded PAGE_TITLE / decoded URL-path fallback;
- generic lowercase `intel` is not an Intel surface match;
- ambiguous `T Inc` is not an AT&T organization alias;
- `Micron Ventures` is not promoted to Micron parent association;
- no article-level post-hoc alias edits.

Raw GKG archives remain under ignored `data/cache/candidate_gdelt/`.

### Parser defect found and fixed

The first expanded run stopped on:

`_csv.Error: field larger than field limit (131072)`

This was a parser/instrumentation limit, not a GDELT semantic result.

The probe now explicitly raises the Python CSV field limit to 16 MiB and the same frozen association rules are used after the fix.

## Temporal sampling design

Representative UTC days remain unchanged:
- 2018-01-02
- 2021-06-15
- 2023-06-15

To test whether the prior density result was an artifact of a single afternoon window, the new deterministic grid uses:
- anchor hours: 00, 03, 06, 09, 12, 15, 18, 21 UTC;
- bins per anchor: :00, :15, :30, :45;
- 32 requested 15-minute bins per representative day;
- 96 requested bins total.

Machine-readable evidence:
- `experiments/LAB-001-market-loom/manifests/gdelt-temporal-density-expansion.json`

### Availability

- requested bins: 96
- available bins: 92
- unavailable bins: 4

Missing 2018 GKG archives:
- `20180102090000`
- `20180102120000`
- `20180102124500`
- `20180102151500`

Missing files are recorded as missing.
They are **not** manufactured as zero rows and are not shifted to another timestamp.

## Expanded density evidence

The table below aggregates the 24 one-hour windows (8 per representative day).
A zero window means an available one-hour sampled window with zero rows under the frozen candidate association contract.

| Issuer | Total rows | 2018 / 2021 / 2023 rows | Zero windows / 24 | Windows <50% active bins | Median rows/window |
| --- | ---: | --- | ---: | ---: | ---: |
| INTC | 259 | 90 / 75 / 94 | 0 | 1 | 6.5 |
| GILD | 48 | 29 / 13 / 6 | 12 | 17 | 0.5 |
| GOOG | 2,034 | 714 / 560 / 760 | 0 | 0 | 86.0 |
| BABA | 63 | 31 / 14 / 18 | 6 | 11 | 2.0 |
| BA | 710 | 106 / 502 / 102 | 0 | 0 | 13.0 |
| DIS | 1,350 | 419 / 428 / 503 | 0 | 0 | 38.0 |
| T | 15 | 0 / 5 / 10 | 16 | 20 | 0.0 |
| WMT | 510 | 172 / 132 / 206 | 0 | 0 | 15.0 |
| FDX | 81 | 12 / 33 / 36 | 6 | 12 | 2.0 |
| MU | 35 | 5 / 1 / 29 | 18 | 21 | 0.0 |

Distinct sources by representative day show the same broad pattern:
- INTC: 76 / 59 / 73
- GILD: 28 / 13 / 6
- GOOG: 416 / 371 / 473
- BABA: 24 / 11 / 13
- BA: 91 / 305 / 93
- DIS: 289 / 334 / 339
- T: 0 / 5 / 10
- WMT: 116 / 115 / 167
- FDX: 12 / 31 / 34
- MU: 5 / 1 / 19

### Interpretation limit

This is still an instrumentation sample:
- one representative calendar day per sampled year;
- 24 distributed one-hour windows total;
- not a final universe estimate;
- not a detector-performance measurement.

It is sufficient to show that the original afternoon window was **not the sole cause** of the observed cross-issuer sparsity.
It is not sufficient to freeze a final issuer universe.

## Deterministic org-only audit expansion

Machine-readable evidence:
- `experiments/LAB-001-market-loom/manifests/gdelt-org-only-audit-expansion.json`

Selection was fixed before manual article review:
- exclude hashes already present in the prior manual audit;
- select by ascending `sha256(ticker|org_only|gdelt_stamp|url)`;
- take two lowest-hash new org-only rows for low-signal issuers `GILD`, `BABA`, `FDX`, and `MU`;
- take one lowest-hash new org-only row for every other issuer that has org-only evidence;
- AT&T contributes no org-only row because D-014 forbids ambiguous `T Inc`.

New audit size: 13 rows.

Labels:
- direct: 2
- incidental_valid: 5
- probable_page_contamination: 0
- unresolved: 6

Examples of verified real-but-incidental organization evidence include:
- Gilead in a broad U.S. market roundup;
- FedEx as historical context in a Reuters workplace-shooting story;
- Micron in a broad market snapshot;
- Intel as secondary customer/platform context in a Tego Cyber story;
- Google/YouTube as secondary platform context in a Facebook-censorship article.

Two reviewed rows were direct subject evidence:
- Disney in the Beauty and the Beast / Gaston prequel project;
- Micron as a named company in the micro integrated-circuit market report.

Rows without sufficient retrievable article context remain `unresolved`.
They are not silently counted as valid or invalid.

### Combined org-only diagnostic

Combining the prior 11 org-only rows with the 13 new rows gives 24 reviewed org-only rows:

- direct: 2
- incidental_valid: 8
- probable_page_contamination: 2
- unresolved: 12
- resolved rows: 12
- resolved rows consistent with a real issuer mention: 10 / 12

This remains a small deterministic/stratified diagnostic.
**Do not report 10/12 as generalized production precision.**

The important result is semantic:
- org-only can carry real issuer mentions;
- many of those are incidental rather than primary topic;
- page/template contamination has already been observed;
- half of the expanded combined org-only diagnostic remains unresolved because the historical article context is not reliably recoverable.

## Architecture decision

Decision D-015 records:

> Do not pin GDELT using the current top-10 FNSPID-derived issuer set plus the D-014 issuer-mention contract alone.

Therefore Option A is rejected as the source-pin architecture in its current form.

Continued GDELT evaluation must explicitly test both:
- **Option C:** a development-only GDELT issuer-universe qualification rule;
- **Option B:** a dedicated association/topicality validation layer or equivalent frozen inclusion contract for organization-only candidates.

This does not mean GDELT is rejected.
GDELT remains the strongest surviving source candidate, but the source pin stays deferred.

## Why source pin remains deferred

The expanded evidence does not yet freeze:
- final issuer universe;
- development-only universe qualification thresholds;
- final association/topicality inclusion rule;
- redesigned chronological splits;
- 15-minute feature-window implications;
- target-event / SEC implications.

Therefore:
- no source-pin proposal is finalized in this block;
- no protocol v1.1 is drafted;
- no transition to S20 occurs.

## Tests

Full unittest suite after the new probe utility:

- 34 tests passed
- 0 failed

The five new GDELT tests cover:
- the 96-bin deterministic sampling grid;
- Intel generic-lowercase guard;
- AT&T `T Inc` ambiguity guard;
- Micron Ventures subsidiary guard;
- AT&T normalization semantics.

## Exact next action

Remain in S10.

1. Define a **development-only** GDELT issuer-universe qualification design using multiple deterministic calendar days, so issuer selection cannot depend on later-period/holdout behavior.
2. Use later representative periods only as drift validation after the selection rule is frozen.
3. Define and empirically validate a reproducible association/topicality rule for org-only candidates; do not promote unresolved/page-template evidence to final issuer inclusion.
4. Recompute candidate density under the proposed universe + association/topicality contract.
5. Only if that evidence is defensible, prepare the GDELT source-pin proposal with cadence, feature-window, split, missing-bin, source-identity, and SEC/target implications.
6. Draft protocol v1.1 only after source, clock, association, universe, split, feature, target, and missing-data semantics are frozen.
7. Re-enter S20 only after the redesigned protocol is locked.

No benchmark work is authorized.
