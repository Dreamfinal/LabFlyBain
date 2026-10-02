# Code — untuned round 1

D-059 owner-directed development run completed **40/40 ticks, 686 records**, once in a fresh isolated Python process. No parameter search, tuning feed, gold, holdout or LLM call. Defaults were locked before seeing results: Jaccard .5, lift, SIGNAL 2, WATCH ratio .5. This is the untuned lift baseline, not a grid-selected strongest Code configuration.

| Measurement | Result |
|---|---:|
| Whole subprocess wall, including initialization and exit polling | 0.679109 s |
| CPU user+kernel, snapshot before final stdout/exit | 0.562500 s |
| Last live sampled CPU, a later lower bound | 0.578125 s |
| Tick p50 / p95, linear empirical quantiles | 8.163 / 14.976 ms |
| Sum of measured tick paths | 0.348126 s |
| Sampled peak process-tree RSS | 35.152 MiB |
| Observed RSS integral | 0.016209 GiB·s |
| RSS samples / observed span | 6 / 0.559201 s |
| Uncovered startup/exit wall | 0.119908 s |
| Inference input / output / total tokens | 0 / 0 / 0 |
| Distinct prediction IDs | 356 |
| Latest WATCH / SIGNAL IDs | 330 / 26 |
| WATCH / SIGNAL emissions | 373 / 87 |
| Total emissions | 460 |
| WATCH → SIGNAL IDs | 16 |
| Distinct raw IDs cited across all versions | 474 |
| One-record / one-source first predictions | 351 / 352 |
| Candidate versions omitted by output caps | 0 |

The CPU snapshots omit some final write/teardown time; they are not certified full-process CPU totals. RSS sampling is nominally 100 ms, with actual timestamps saved. Its sampled peak can miss transients and the integral covers only adjacent observed samples. Full memory cost qualification is **false** because gaps are left unknown. No dollar charge or cost-per-useful-event is inferred. Zero inference tokens does not mean free computing. Local measured paths include feed read/decode, features, state/output JSON round trips, schema validation and input/output writes; whole process wall additionally charges imports/init/receipts. Setup and source acquisition are excluded from competitive runtime.

Independent artifact audit finds no input/output hash, causal-prefix, evidence-order or first-date error. Every saved input line equals the original feed line. Maximum full JSON response was 11,092 bytes. Final state had 357 persistent lexical clusters; the empty-token cluster did not emit. No failed news attempt or replay occurred. Code and Fly used byte-identical replay harness/config/schema/spec sources, separately reading the same feed.

Manual quality inspection uses first 10 and last 10 IDs by first round/id, reviewing their first emission and all cited title/URL evidence. It is a deterministic **nonrandom, nonblind 20-item development sample**, not a precision estimate. Findings:

- The outputs correctly surface literal terms for Chrome Arm support, Intel results and Boeing events, but do not produce the coherent event explanations seen in Luna's sample. Most initial predictions cite one record, consistent with the default WATCH threshold admitting singletons.
- URL-path vocabulary enters the permitted algorithm: `article284719621`, `a24a1e3a9b` and `c85045ee80b7b3` appear in relations. This is observed noise under the frozen tokenizer, not an unknown/future citation. It should not be interpreted as a meaningful news relation.
- Generic terms such as `but`, `after`, `can` and `everyone` occupy top-term slots. Keyword co-occurrence is supported by raw text but often unhelpful for an editor.
- Two separate late predictions cover differently worded reports about a child at Walmart in freezing weather. IDs do not imply two independent news events, and issuer mentions alone do not establish investment relevance. The dating-app and shopping-item predictions show the same relevance limitation.

These examples and raw citations are saved in `quality-sample.json` and `quality-review-notes.json`. No blind reference exists for recall or trader-story precision. Do not treat 356 IDs or 474 cited records as 356 useful stories or a recall score. No results were repaired or used to adjust thresholds after the run.

Evidence directory: `C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/round1-v1/code/`. Contains all 40 inputs/outputs/receipts, summary, pre-run source/config hashes, RSS samples, discovery index, integrity audit, sample and extra statistics. Feed SHA256 `9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7`. See [combined report](ROUND1_REPORT.md) and [next-round plan](ROUND2_PLAN.md).
