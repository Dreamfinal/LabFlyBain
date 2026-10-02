# Simple execution plan — Raw-News Arena v4

Owner direction: keep execution simple and proceed. D-049/D-050 scientific intent and D-051 runtime simplification remain binding.

## 1. Make Luna work, then lock the experiment (S10)

Use ordinary native Codex, its default endpoint and the dedicated clean login. Reuse the verified tools-off configuration. Run two synthetic ticks, replay Luna's state exactly, and record valid output, usage and actual elapsed time. No proxy or endpoint investigation. Once this passes, freeze the existing protocol, selected dates and hashes; advance to S20.

## 2. Build the comparison from local files (S20–S50)

Download the already selected historical archives once. Materialize one chronological raw feed as local JSONL files. Every contestant reads the same records in the same order. Preserve empty ticks and repeated news. Keep gold and holdout files separate from tuning access.

Build and freeze blind gold first (S30), then Code and actual Luna baselines (S40), then Fly's independent sensory front-end and pinned circuit (S50). Use the existing predeclared algorithms and tuning grids. Use one serial replay loop and plain file artifacts; no new service, database, scheduler or platform.

## 3. Run once and report (S60–S90)

Check equivalent inputs and measurements on non-holdout data (S60). Run the untouched holdout once (S70). Report Recall, Precision, MatrixMatchQuality, DiscoveryScore, Time, Cost and Overall from the complete measurements (S80), then record the recommendation and owner decision (S90).

## Keep fixed

- Competitors: CODE-STRONG-v4, FLY-BIO-v4, actual gpt-6-luna/high.
- Raw news only; each contestant discovers its own relations, baseline, WATCH and SIGNAL.
- Existing selected dates, scoring rules, resource caps and state order.
- No holdout tuning, post-result repair, date replacement or holdout rerun.

The exact current step and any measured blocker are in current_state.md. A failed native check stops that attempt; it does not authorize another infrastructure project.
