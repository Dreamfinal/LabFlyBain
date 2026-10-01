# 2026-10-01 — S10 GDELT development-only qualification and topicality contract

## Scope

This work block continues LAB-001 in `S10 — LAB_READY / redesign_required`.

It does **not**:
- benchmark Classical Code, LLM, Fly-Bio, Fly-inspired, or any hybrid;
- train or tune a detector;
- calculate Recall, NTAR, latency, quality, or cost;
- pin GDELT;
- draft protocol v1.1;
- authorize S20.

The work executes the D-015 next action: freeze a development-only issuer qualification design, validate a conservative association/topicality rule, recompute density under that combined contract, and then decide whether the evidence is sufficient to prepare a source-pin proposal.

## Repository start

Startup sequence confirmed:
- state: `S10 — LAB_READY`;
- status: `redesign_required`;
- starting commit: `b71d8ed — expand GDELT density and audit evidence`;
- fetched local `main` matched `origin/main`;
- working tree was clean.

D-013, D-014, and D-015 remained authoritative.

## Frozen qualification configuration

Created:
- `experiments/LAB-001-market-loom/gdelt_qualification_config.json`

The rule was written before the new development sampling run and before the new later-period drift recomputation.

### Development-only calendar

Calendar rule:
- years: 2018, 2019, 2020 only;
- months: January, April, July, October;
- day selection: second Tuesday of each selected month;
- fixed sample times: 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, 21:00 UTC;
- one 15-minute GKG observation bin per sample time.

Explicit development days:
- 2018-01-09
- 2018-04-10
- 2018-07-10
- 2018-10-09
- 2019-01-08
- 2019-04-09
- 2019-07-09
- 2019-10-08
- 2020-01-14
- 2020-04-14
- 2020-07-14
- 2020-10-13

This requests 96 development-only bins. The evidence budget matches the prior 96-bin expansion while distributing it across twelve deterministic calendar days rather than one day per sampled year.

### Surface-required topicality contract

Frozen contract name:
- `surface_required_v1`

Primary inclusion requires the issuer to pass the existing strict alias-specific PAGE_TITLE or decoded URL-path surface rule.

Implications:
- `org_and_surface` rows are eligible;
- `surface_only` rows are eligible;
- `org_only` rows are excluded from the primary stream and retained as diagnostics;
- multiple issuers remain allowed when each issuer independently passes its surface rule;
- D-014 semantics remain `issuer mention candidate, not primary topic`;
- no post-hoc article-level alias changes are allowed.

This is deliberately conservative. It does not claim that every included row is a primary-topic article.

### Qualification gates

All gates are required:
- active development-day fraction >= 0.75;
- at least 3 active sampled days in each development year;
- active sampled-bin fraction >= 0.20;
- median distinct sources per active sampled day >= 2;
- at least 24 distinct sources across the development sample.

If a future candidate pool yields too few issuers, the rule must not be relaxed after looking at later periods. The source/universe design must return to S10 redesign instead.

Later-period evidence has no issuer selection effect.

## Topicality validation

Created:
- `experiments/LAB-001-market-loom/manifests/gdelt-topicality-validation.json`

Input audits:
- `gdelt-issuer-association-manual-audit.json`
- `gdelt-org-only-audit-expansion.json`

Unique reviewed rows across the two committed diagnostics: 45.

Surface-confirmed strata:
- reviewed rows: 21;
- probable-page-contamination or unresolved rows: 0.

Org-only stratum:
- reviewed rows: 24;
- direct: 2;
- incidental valid: 8;
- probable page contamination: 2;
- unresolved: 12;
- contamination or unresolved: 14.

Interpretation:
- the existing deterministic audits support using surface confirmation as a conservative S10 inclusion gate;
- the org-only evidence remains unsuitable for unconditional primary-stream inclusion;
- these diagnostics are not a random production sample and must not be reported as production precision.

## Development-only qualification run

Created:
- `src/labflybain/gdelt_qualification.py`
- `tests/test_gdelt_qualification.py`
- `experiments/LAB-001-market-loom/manifests/gdelt-development-qualification.json`

Requested development bins: 96.
Available bins: 91.
Missing bins:
- `20180109090000`
- `20201013000000`
- `20201013030000`
- `20201013060000`
- `20201013210000`

Missing bins are recorded as missing, not converted to zero and not shifted.

The current candidate pool is still the existing deterministic top-10 FNSPID development-period pilot. It is **not** the final LAB-001 universe.

| Issuer | Qualified | Active days / 12 | Active-bin fraction | Distinct sources | Median sources / active day | Included rows | Org-only excluded |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| INTC | no | 7 | 0.176 | 15 | 2.0 | 18 | 524 |
| GILD | no | 5 | 0.066 | 7 | 1.0 | 7 | 18 |
| GOOG | yes | 12 | 0.967 | 464 | 29.0 | 777 | 2,288 |
| BABA | no | 10 | 0.231 | 21 | 1.0 | 26 | 72 |
| BA | yes | 12 | 0.637 | 141 | 12.0 | 179 | 577 |
| DIS | yes | 12 | 0.769 | 155 | 13.5 | 218 | 1,034 |
| T | no | 4 | 0.055 | 8 | 2.0 | 11 | 0 |
| WMT | yes | 12 | 0.637 | 127 | 11.5 | 193 | 669 |
| FDX | no | 7 | 0.099 | 10 | 1.0 | 10 | 102 |
| MU | no | 4 | 0.044 | 4 | 1.0 | 4 | 23 |

Qualified ranking under the frozen rule:
1. GOOG
2. DIS
3. BA
4. WMT

Failure patterns:
- INTC fails development coverage/bin/source floors despite adequate median sources on active days;
- BABA reaches 10/12 active days and the bin floor but fails source-diversity floors;
- T, FDX, GILD, and MU fail multiple temporal/source-density gates.

These are source-instrumentation qualification results, not detector-quality results.

## Later-period drift validation

Created:
- `experiments/LAB-001-market-loom/manifests/gdelt-qualification-drift-validation.json`

The qualified set was loaded from the development manifest. The later sample could not add/remove issuers or modify thresholds.

Drift dates:
- 2021-06-15
- 2023-06-15

Each date used the already-defined 32-bin distributed grid:
- eight anchor hours;
- four 15-minute bins per anchor.

Requested later bins: 64.
Available later bins: 64.

For the four development-qualified issuers, each cell is `rows / active bins / distinct sources`:

| Issuer | 2021-06-15 | 2023-06-15 |
| --- | ---: | ---: |
| GOOG | 130 / 28 / 106 | 206 / 32 / 142 |
| DIS | 149 / 26 / 134 | 132 / 26 / 92 |
| BA | 184 / 19 / 144 | 15 / 13 / 14 |
| WMT | 20 / 13 / 17 | 60 / 23 / 55 |

Measured interpretation:
- GOOG and DIS remain dense and source-diverse in both later samples;
- WMT remains active in both, with materially higher 2023 density than 2021;
- BA remains multi-source and active in 2023 but shows a large volume/source decline relative to the 2021 sample;
- later drift does not change the development-qualified set.

## Source-pin decision

The new evidence validates a **development-only qualification path** and a conservative **surface-required topicality contract** for continued S10 work.

It does **not** yet justify a GDELT source pin for LAB-001.

Reason:
- the validation pool contains only the prior 10 pilot issuers;
- only 4 / 10 pass the frozen qualification gates;
- the intended LAB-001 universe remains 100 issuers unless a future protocol redesign explicitly changes that target;
- scalable legal/brand alias construction for a much broader issuer pool is not frozen;
- redesigned split, feature-window, target-event, SEC, and missing-data semantics are not yet frozen.

Therefore no GDELT source-pin proposal is prepared in this work block.

## Decision

D-016 freezes the development-only qualification and surface-required inclusion contract for continued GDELT S10 evaluation.

D-013 and D-014 remain unchanged.
D-015 remains satisfied only at the architecture-path level; it does not imply the source is pinned.

## Tests and checks

- new qualification tests: 5 passed;
- full unittest suite: 39 passed, 0 failed;
- new JSON artifacts parse successfully;
- `git diff --check` passes.

Raw GKG archives remain ignored under `data/cache/candidate_gdelt/`.

## Exact next action

Remain in S10.

1. Build a broader **development-only** issuer candidate pool large enough to test whether the intended 100-issuer LAB-001 universe is feasible under GDELT. Do not use 2021-2023 GDELT density, model performance, or future market outcomes for candidate selection.
2. Freeze a scalable issuer identity/alias registry policy for that broader pool before GDELT coverage inspection. Preserve the existing ambiguous-name, subsidiary, former-name, and safe-surface guards.
3. Apply the already-frozen `surface_required_v1` topicality contract and development qualification gates without relaxing them after later-period inspection.
4. If at least the required universe size can be defensibly qualified, run later-period drift validation only after selection and then prepare the source-pin proposal.
5. If the intended universe cannot be supported, remain in S10 and explicitly redesign source/universe scope rather than lowering gates post hoc.
6. Do not draft protocol v1.1 or return to S20 until source, clock, association, universe, split, feature, target, and missing-data semantics are frozen.

No benchmark work is authorized.
