# 2026-10-01 - S10 free-source follow-up documentation screen 04

## Intent

Test the remaining high-value architecture class from D-025: original-publisher/open-license components that could serve as a GDELT complement or as part of an explicitly frozen publisher federation.

D-021 remains unchanged. This is documentation-only work.

## Evidence boundary

- No candidate article records acquired.
- No issuer coverage inspected.
- No paid access, trials, credits, or evaluation access used.
- D-016 thresholds and D-017 aliases/mappings unchanged.
- No later-period/model/target evidence used.
- Protocol v1.1, S20, benchmark, training, tuning, Recall, NTAR, latency, cost, and quality work remain prohibited.

Machine-readable result:
- `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-04.json`

## The Conversation

The Conversation has long-lived archives and a Creative Commons Attribution/NoDerivatives republication model. Its current guidance allows free republication subject to conditions, but explicitly prohibits systematic republication of all articles and states that commercial non-journalism usage may require license fees.

For LAB-001 the required operation is automated bulk historical ingestion/retention for internal company processing, not ordinary one-by-one republication. Public documentation does not explicitly authorize that path at $0. Result: **fail closed before data access**.

Documentation:
- https://theconversation.com/us/republishing-guidelines

## Global Voices

Global Voices is documented under CC BY and explicitly supports both commercial and non-commercial republication with attribution. This is a strong licensing fit.

However, the reviewed public documentation does not establish a historical machine-readable time-of-day original-publication or first-observed field that can be frozen as `available_at_utc` across 2018-2020. D-021 does not allow later retrieval time or undocumented page metadata to be treated as the causal clock.

Result: **reject before data access on causal-clock documentation**.

Documentation:
- https://wiki.creativecommons.org/wiki/Case_Studies/Global_Voices_Online

## Mongabay

Mongabay has substantial pre-2018 archives, original publisher identity, and extensive RSS/XML feed infrastructure. Articles carrying the stated CC BY-ND 4.0 license are commercially reusable subject to the license.

The reviewed public archive/feed documentation does not explicitly define a historical original-publication or first-observed time-of-day field for the 2018-2020 archive. The general copyright page also requires checking the license actually stated on the relevant material.

Result: **reject before data access on causal-clock documentation**.

Documentation:
- https://news.mongabay.com/copyright/creative-commons/
- https://news.mongabay.com/topics/
- https://www.mongabay.com/xml/list.html

## Horizon Magazine

Horizon Magazine explicitly permits republication under CC BY 4.0 and offers RSS feeds. Historical articles from 2018 are publicly accessible.

The reviewed historical pages expose calendar publication dates, while the public republication/feed documentation does not establish a historical time-of-day publication or first-observed semantic across the frozen 2018-2020 calendar. Date-only evidence cannot be converted into a 15-minute causal clock.

Result: **reject before data access on causal-clock documentation**.

Documentation:
- https://projects.research-and-innovation.ec.europa.eu/en/horizon-magazine/republish-our-stories

## Result

Four original-publisher/open-license components were screened. None clears every D-021 pre-data gate, so none may be used to create a new GDELT complement architecture or publisher federation at this checkpoint.

This screen is important because it tests the main escape route left after D-025: bypassing aggregators and third-party archive licensing by using publishers that grant reuse rights themselves. Licensing improves, but historical causal-clock documentation remains the recurring blocker; The Conversation additionally has bulk/commercial-use restrictions.

## Durable decision

Record D-026:
- keep D-021 unchanged;
- The Conversation, Global Voices, Mongabay, and Horizon Magazine do not advance;
- no new complement architecture is authorized;
- no data acquisition, schema probe, or coverage inspection is authorized;
- remain in S10 / `redesign_required`.

## Tests and checks

- Added `tests/test_source_documentation_gate_v2_followup_04.py` with 3 integrity tests.
- Targeted D-026 tests: 3 passed, 0 failed.
- Full unittest suite: 73 passed, 0 failed.
- `git diff --check`: passes.
- No candidate article records or issuer coverage were acquired or inspected.

## Exact next action

Remain in S10.

Continue only if a genuinely new source or original-publisher component has documentation that resolves the two remaining recurring gaps simultaneously:
1. explicit $0 commercial automated internal-use/retention permission; and
2. a documented historical time-of-day original-publication or first-observed clock across 2018-2020.

Do not repeatedly screen open-license publishers whose archive documentation is date-only or silent on the causal clock.
