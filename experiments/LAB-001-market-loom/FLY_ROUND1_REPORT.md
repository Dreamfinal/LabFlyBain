# Fly — untuned round 1

D-059 owner-directed development run completed **40/40 ticks, 686 records**, once in a fresh isolated Python process. No tuning, grid search, tuning feed, gold, holdout or LLM call. Pre-result defaults: EG4, IG1, decay .5, normalization1, SIGNAL .05, WATCH ratio .5. The independent frontend builds lexical pairs and its own title/source histories. It uses the pinned **127 direct presynaptic neurons → 2 DNp01 targets, 1177 signed synapses** per-edge topology; this is a sensory abstraction, not a full fly-brain language model. No Code token/clustering/source/statistical helpers are imported.

| Measurement | Result |
|---|---:|
| Whole subprocess wall, including initialization and exit polling | 120.384147 s |
| CPU user+kernel, snapshot before final stdout/exit | 119.250000 s |
| Last live sampled CPU, a later lower bound | 119.296875 s |
| Tick p50 / p95, linear empirical quantiles | 3.179983 / 6.140286 s |
| Sum of measured tick paths | 119.984508 s |
| Sampled peak process-tree RSS | 94.160 MiB |
| Observed RSS integral | 8.958599 GiB·s |
| RSS samples / observed span | 1072 / 120.258957 s |
| Uncovered startup/exit wall | 0.125190 s |
| Inference input / output / total tokens | 0 / 0 / 0 |
| Distinct prediction IDs | 1079 |
| Latest WATCH / SIGNAL IDs | 0 / 1079 |
| WATCH / SIGNAL emissions | 0 / 1280 |
| One-record / one-source first predictions | 965 / 985 |
| Distinct raw IDs cited across all versions | 420 |
| Rounds reaching 32 delivered predictions | 40 of 40 |
| Candidate versions omitted by output caps, summed per tick | 70,383 |
| Emissions with confidence exactly 1 | 1280 of 1280 |
| Final internal lexical patterns | 15,541 |

All delivered emissions were SIGNAL and their confidence saturated at 1. Therefore the confidence/id sorting used the ID tie-break among delivered top candidates; it is not a meaningful calibrated ranking of trader relevance. WATCH exists in the implementation, but this default run did not deliver WATCH predictions. The omitted count is candidate **versions summed over ticks**, not 70,383 distinct missed stories. No negative outputs were discarded from the saved run.

Independent audit finds no input/output hash, causal-prefix, evidence-order or first-date error. Maximum full JSON response was 23,397 bytes. Both contestants read exactly the same canonical feed. Per-run manifest pins topology SHA256 `551dfb3d91a861afbbf795e699b22e25cae9f4aaec1cbf9675418dc06a0ae7ab`. No failed news attempt or replay occurred.

Manual quality review uses the same first10/last10 unique-ID rule as Code and Luna, examining all first-emission raw citations. This nonrandom, nonblind 20-item sample is not precision/recall. Literal pairs such as Boeing/restricts and Amazon/investigates retain useful terms, but generic pairs such as `aircraft/how`, `but/mixed`, `full/selfies` and `big/while` also receive SIGNAL. Multiple pairs come from the same underlying headline; 1079 IDs are not 1079 events. Pairs supported by the URL path can be absent from the displayed title: Boeing/grounded is such an example; its claim is literal title/path co-occurrence, not independent verification of grounding. No story-level inference should be read into it.

Fly is substantially slower than Code **for these two measured local implementations**. Increasing pattern history and repeated diagnostic serialization are plausible contributors. In particular, source inspection shows `_private_state` repeatedly rebuilding JSON while shrinking a diagnostic list to 6000 bytes, even though the v4 private-state limit only applies to Luna. This unnecessary Fly diagnostic cap is preserved as a round-1 implementation defect/optimization candidate. It was not profiled in this run, so its share of the 120 seconds is unknown; do not attribute all overhead to connectome math or claim a measured optimization gain. No correction or tuning is applied after observing results.

CPU snapshots are incomplete at final write/teardown. Nominal100ms RSS samples have real timestamps; sampled peak may miss transients. Integral excludes startup/exit gaps, making full memory cost qualification **false**. Zero inference tokens leaves nonzero CPU/RAM cost, and billing remains unknown. Timing charges this implementation's feed decoding, sensory/pattern/state computations, JSON, validation and file writes; source acquisition and root/worker implementation effort are outside competitive runtime.

Evidence directory: `C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/round1-v1/fly/`. Contains all 40 inputs/outputs/receipts, summary, pre-run hashes, RSS samples, discovery index, integrity audit, sample and extra statistics. Feed SHA256 `9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7`. See [combined report](ROUND1_REPORT.md) and [next-round plan](ROUND2_PLAN.md).
