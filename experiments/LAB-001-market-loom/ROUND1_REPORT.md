# Round 1 — all three competitors complete, no tuning

Owner D-059 designates the preserved Luna session as round 1 and adds fresh-state Code/Fly replays on the **same 686 raw records / 40 chronological ticks**. Code and Fly each ran once with pre-result defaults from `ROUND1_CONFIG.json`; no search or outcome-selected thresholds. All original Luna faults and its coaching/serialization costs remain in its result. No tuning or round-2 execution has started. Formal v4 remains S30 with incomplete blind gold and sealed holdout.

| Measured result | Luna High | Code lift | Fly |
|---|---:|---:|---:|
| Accepted/completed ticks | 40 | 40 | 40 |
| Distinct prediction IDs | 53 | 356 | 1079 |
| Latest WATCH / SIGNAL IDs | 37 / 16 | 330 / 26 | 0 / 1079 |
| Emissions | 141 | 460 | 1280 |
| Distinct cited raw IDs | 241 | 474 | 420 |
| Inference input tokens | 21,709,932 | 0 | 0 |
| Cached-input subset | 21,296,896 | 0 | 0 |
| Uncached-input difference | 413,036 | 0 | 0 |
| Output tokens | 127,754 | 0 | 0 |
| Reasoning subset of output | 45,382 | — | — |
| Total inference tokens | 21,837,686 | 0 | 0 |
| Measured whole workflow/process wall | 59m51s | 0.679s | 120.384s |
| Last live sampled CPU lower bound | unavailable | 0.578s | 119.297s |
| Sampled peak RSS | unavailable | 35.152 MiB | 94.160 MiB |
| Observed partial RSS integral | unavailable | 0.016209 GiB·s | 8.958599 GiB·s |

**Timing scopes differ:** Luna is a full interactive session including setup, tools, coaching, retries and pauses (active task47m41s); Code/Fly are local processes including initialization and their own read/process/JSON/validation/output paths. Table is measured operational experience, not a pure LLM-vs-algorithm speedup or formal cost score. Code/Fly share the same replay harness hash and conventions. CPU misses final teardown, memory has explicit unmeasured startup/exit gaps; full memory cost qualification is false. Billed dollars, local compute tariffs and cost per useful story are not established. Root orchestration and worker/reviewer implementation/model usage are excluded from **contestant execution**; this table is not the total R&D project bill.

ID and citation counts measure output volume, not semantic event deduplication, useful coverage or recall. Confidence has different meanings across contestants and is not calibrated. No common blind reference exists to declare a quality winner.

What round 1 exposes:

- **Luna:** The existing 20-item review shows coherent headline/event explanations, with a wrong extra evidence citation and timing/causal overreach. Round13 reused round12's file and round18 reused round17's after build errors. Seven rejections and root format help remain disclosed. Accepted40 is not40 clean independent analyses. Cache constituted98.10% of input and is counted within reported input, not subtracted from total usage.
- **Code:** Fastest of the two measured local implementations. Its output often gives single-headline lexical fragments, generic vocabulary and URL identifiers. Two differently worded Walmart-child reports produce separate IDs. Many issuer mentions have weak investment relevance. It performs detection/co-occurrence rather than Luna's event explanation.
- **Fly:** Every tick fills the32-output cap. All1280 delivered emissions have confidence1 and SIGNAL, including weak pairs and many pairs from the same story. 70,383 candidate versions are omitted across ticks; this is not a distinct missed-story count. Source inspection identifies costly repeated diagnostic JSON shrinking as a candidate bottleneck, but it was not profiled or fixed in this round. No biological advantage is established.

All40 Code/Fly input lines and receipt hashes match the frozen feed; independent causal/evidence/date audit has zero structural problems. Rejected/failed news runs: none for either local competitor. Their implementation tests and repository regression suite pass **217 tests**. Independent pre-run review checked Code/config/first dates and identified a Fly cap-policy difference; it was repaired against the common specification before Fly's first news input. Display clipping and schema/cap fixes were pre-run transport fixes, not outcome tuning. No source/config changed after its contestant news replay.

Reports: [Luna original result](LUNA_SESSION_REPORT_V1.md), [Code](CODE_ROUND1_REPORT.md), [Fly](FLY_ROUND1_REPORT.md). A deterministic first10/last10 ID evidence sample is stored for each contestant. Manual remarks are exploratory and nonblind; do not extrapolate the sample to precision or declare a formal winner. Full local raw outputs stay outside Git under `C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/round1-v1/`. Machine-readable source/config/resource manifests and audits accompany each run. Original Luna directory remains unchanged.

Next is [the round-2 plan](ROUND2_PLAN.md): diagnose these faults, predefine shared quality assessment, tune with a logged scope, freeze and replay in fresh states. The owner hypothesis is that all three improve; the report must retain any mixed/negative outcome. A new Luna High chat must carry no prior conversation/answers/state. A new chat does not establish zero provider caching; report actual cached/uncached usage and optionally a clearly labeled uncached-rate normalization if valid pricing becomes available. OpenAI explains matching-prefix reuse and implicit caching in its [official documentation](https://developers.openai.com/api/docs/guides/prompt-caching); this does not establish a Desktop cache-off switch or actual billed cost.
