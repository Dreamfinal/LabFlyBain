# LAB-001 Protocol v3.1 — Local Semantic Editor Baseline

## Status

S40 baseline-repair freeze under D-048 before any semantic holdout output.

The prior cheap-detector holdout result is preserved as preliminary pairwise evidence only. This specification repairs the missing S40 LLM-baseline gate. It must not change Code, Fly, historical windows, blind labels, features, or the already observed cheap-detector result.

## Model selection rule

Choose the largest installed **standard general-purpose instruction model**, excluding:
- custom roleplay/persona models;
- translation-only models;
- embedding models;
- organization/domain-specific fine-tunes.

Installed eligible standard candidates include:
- `gemma4:12b-it-qat` — 11.9B;
- `qwen3:8b` — 8.2B;
- `llama3.1:8b` — 8B;
- `qwen2.5:7b` — 7B;
- `gemma3:4b` — 4B.

The rule selects `gemma4:12b-it-qat`.

## Pinned runtime/model

- Runtime: Ollama 0.32.9
- Model tag: `gemma4:12b-it-qat`
- Ollama listed model ID: `38044be4f923`
- Architecture: gemma4
- Parameters: 11.9B
- Quantization: Q4_0
- Context length: 262144
- Model blob: `sha256-faff1a63667fac17ac5e777f47114688fcefea96e220e211aaa8d62c2c4561f1`
- Projector blob: `sha256-e70b0e5cd80323d5d588b4ed06780356b7b1ba03995a4b8164c6ae9db0ff5989`
- Local billed API cost: USD 0

Frozen generation options:
- temperature: 0
- seed: 20261002
- num_predict: 96
- tools/web: none
- streaming: false
- output format: JSON

## Input

One canonical active-tick semantic package.

The editor sees:
- actual frozen issuer ticker;
- current UTC tick;
- only GDELT records causally observable in the trailing 60 minutes;
- source/origin, title surface, URL, and timestamps.

The editor does not see:
- Code/Fly state or score;
- route membership;
- blind reference labels;
- SEC anchors;
- market prices/returns;
- future records.

## Frozen instruction

You are an investment-news editor making a decision at the CURRENT tick.

Using only the causal records supplied:
- IGNORE when there is no clear investment-relevant development worth expensive editorial work.
- INVESTIGATE when the evidence suggests a potentially material/new company development but still needs verification/context.
- WRITE when the supplied evidence already supports a clear material investment-news story that traders would reasonably want reported.

Prefer concrete company developments such as earnings/outlook changes, material contracts, regulation/litigation, strategic transactions, leadership changes, major product/platform/business changes, material operational incidents, and other developments with plausible investment significance.

Do not escalate generic stock-pick/listicle content, routine portfolio filings, lifestyle/travel pieces, unrelated local crime, duplicated noise, or mere mentions without a company development.

Judge only what was knowable at the current tick. Do not infer future outcomes.

Return exactly one JSON object:
`{"decision":"IGNORE|INVESTIGATE|WRITE","confidence":0.0}`

## Development freeze rule

S40 may:
- run every active development package;
- fix parsing/transport defects only;
- measure JSON validity and development reference-story recall/yield;
- freeze this exact prompt/runtime after the first schema-valid full development run.

No tuning on tuning/holdout semantic outputs is allowed.

## Later execution

Once the development run is reproducible and frozen:
- revalidate existing Code/Fly freezes without changing them;
- re-run S60 fairness checks including semantic model/runtime hashes/spec;
- in S70 run the same editor once per 218 canonical holdout active package;
- reuse each package output for LLM-everything and the frozen 88 Code / 67 Fly subsets;
- never issue duplicate semantic calls for the same package/path comparison.
