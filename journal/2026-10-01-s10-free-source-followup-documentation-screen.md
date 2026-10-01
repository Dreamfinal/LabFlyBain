# 2026-10-01 - S10 free-source follow-up documentation screen

## Intent

Continue LAB-001 under the owner's explicit choice to keep the existing D-021 constraints unchanged.

The controlling contract remains `experiments/LAB-001-market-loom/source_screen_plan_v2.json`. The $0 source/API/license requirement, commercial-use gate, intended 100-issuer universe, D-016 viability floors, D-017 association protections, chronology, causal-clock semantics, and no-later-period/no-model-selection rules are unchanged.

This work block searches only for genuinely new candidate paths not reviewed in D-022 and applies the documentation/terms gate before any data access.

## Evidence boundary

- Documentation/terms only.
- No candidate-source article/event records acquired.
- No candidate-source issuer coverage inspected.
- No 2021-2023 selection evidence used.
- No SEC target outcomes, market outcomes, model performance, Recall, NTAR, benchmark latency, cost, or quality used.
- No paid access, trial, credit, evaluation account, or purchase used.
- D-016 thresholds unchanged.
- D-017 aliases/mappings unchanged.
- Protocol v1.1 and S20 remain unauthorized.

Machine-readable result:

- `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-01.json`

## Candidate 1 - Cline Center Global News Index / Archer

Result: **reject before data access - reproducible $0 access and required commercial permission are not established**.

Positive documentation:

- Cline Center states that the Global News Index contains more than 190 million unduplicated English-language news stories from 1945 to the present.
- Archer exposes downloadable metadata and extracted features, including URLs, headlines, and publication dates.
- The Illinois Data Bank package for the GNI documentation is marked CC BY.

Documentation:

- https://clinecenter.illinois.edu/project/global-news-index-archer
- https://databank.illinois.edu/datasets/IDB-9029958
- https://odsr.illinois.edu/1837-2/

Hard-gate problem:

- Full GNI/Archer access is account- and eligibility-gated.
- Current Illinois documentation states that Archer is open only to on-campus users with Cline Center permission.
- The public documentation does not establish that another authorized LAB-001 session can reproducibly obtain the required 2018-2020 evidence at $0 without discretionary eligibility/permission.
- The CC BY label on the Illinois Data Bank package does not by itself establish the required commercial automated internal-use rights for the full permission-gated GNI/Archer workflow.

Under D-021, unresolved access reproducibility or commercial permission fails closed.

## Candidate 2 - ICEWS Coded Event Data

Result: **reject before data access - causal clock and minimum news-item shape fail**.

Positive documentation:

- Historical files cover the LAB-001 development era.
- Public schema exposes `story_id` and `publisher`.

Documentation:

- https://www.andybeger.com/icews/reference/icews_sample.html
- https://www.andybeger.com/icews/articles/icews.html
- https://www.andybeger.com/icews/articles/icews-event-data.html

Hard-gate problem:

- ICEWS is a coded political-event dataset, not a documented article/news-item archive.
- The public schema exposes `event_date` as a Date-level field.
- The documented sample does not expose an original-publication timestamp or first-observed/feed timestamp that can populate the frozen `available_at_utc` semantics.
- The public schema also does not expose the required headline/title plus original article URL shape.

Using later retrieval, file times, or inferred article timing would violate the frozen causal-clock contract.

## Candidate 3 - POLECAT Weekly Event Data

Result: **reject before data access - causal clock fails**.

Positive documentation:

- POLECAT covers 2018 onward.
- It is built from more than one thousand media sources and exposes media-source identity.

Documentation:

- https://doi.org/10.7910/DVN/AJGVIT
- https://www.frontiersin.org/journals/political-science/articles/10.3389/fpos.2024.1453640/full
- https://www.mdpi.com/2306-5729/11/7/158

Hard-gate problem:

- POLECAT's `EventDate` represents the inferred real-world occurrence date extracted from article text.
- That is intentionally different from the article publication date.
- D-021 permits only documented original-publication time or documented first-observed/feed-availability time for `available_at_utc`.

Therefore the documented event date cannot be used as LAB-001 causal news availability.

## Candidate 4 - Wikinews structured source citations

Result: **reject before data access - causal clock for cited original sources fails**.

Positive documentation:

- Wikinews content is commercially reusable under Creative Commons attribution terms.
- The Wikinews source template records source URL, title, author, publisher, and date.
- Wikinews policy normally requires multiple independent sources.

Documentation:

- https://en.wikinews.org/wiki/Wikinews:Copyright
- https://en.wikinews.org/wiki/Wikinews:Cite_sources
- https://en.wikinews.org/wiki/Template:Source

Hard-gate problem:

- The structured citation records the cited source date at calendar-date precision, not a documented publication time-of-day or first-observed timestamp.
- A later Wikinews page revision/retrieval timestamp cannot be used to backdate the cited original source.
- Treating Wikinews itself as the original publisher would collapse the external cited publishers into a single derived editorial source and would not provide the intended independently timestamped original-source stream.

Therefore the structured citation index cannot satisfy the frozen causal-clock contract.

## Result

No candidate in this follow-up documentation screen is authorized to proceed to a D-016-calendar schema/provenance probe.

D-022's S10 design failure persists under the unchanged D-021 contract.

This screen does **not** claim that every source on the internet has been exhausted. It records only that these four genuinely new, plausible paths fail at least one frozen pre-data gate.

## Durable decision

Record D-023:

- owner retains the D-021 contract unchanged;
- the four follow-up candidates above do not advance;
- no data acquisition or coverage inspection is authorized;
- remain in S10 / `redesign_required`.

## Tests and checks

- Added `tests/test_source_documentation_gate_v2_followup.py` with 3 integrity tests.
- Follow-up targeted tests: 3 passed, 0 failed.
- Full unittest suite: 64 passed, 0 failed.
- `git diff --check`: passes at the test checkpoint.
- No candidate-source records or issuer coverage were acquired or inspected.

## Exact next action

Remain in S10 under D-023.

Continue only documentation-level discovery of genuinely new candidate architectures that are not in either the D-022 reviewed set or this follow-up set. Prioritize paths that publicly document:

1. non-discretionary reproducible $0 access to 2018-2020 history;
2. explicit commercial automated internal-use permission;
3. documented publication or first-observed timestamps usable as `available_at_utc`;
4. original publisher/source identity;
5. title/headline plus stable item identity/URL;
6. scalable issuer association under the unchanged D-017 rules or a documented source-native stable identifier.

Reject a candidate before data access as soon as any hard gate fails. Only a complete documentation pass may authorize the frozen-calendar schema/provenance probe.
