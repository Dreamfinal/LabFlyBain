# Synthetic Event Generator Specification — D116

Status: S10 proposal; deterministic original data design; no dataset generated.
Use: Synthetic Attention Protocol V0 only.
Provenance: authored for LabFlyBain; no external dataset, FlyWire material, social post, pretrained model, or copied code/weights.

## Generator contract

The future S20 generator is a pure function of `(generator_version, master_seed, episode_index, scenario_id)` and emits two separate outputs: (1) an observable event tape and (2) an evaluator-only truth sidecar. The contestant process receives only the tape after the shared causal encoder. The evaluator receives both after policy execution. Each episode has an explicit start/end; contestant state resets only at the start.

Use an in-repository, independently written SplitMix64 stream with fixed unsigned 64-bit arithmetic and fixed conversion rules, rather than relying on interpreter-global random state. Every random draw is addressed by `(episode_seed, stream_id, draw_index)` so adding an unrelated field does not silently shift other draws. The generator version and all parameters are recorded in the manifest. Seeds are explicit integers; identical inputs must produce byte-identical canonical JSONL outputs on supported runtimes.

## Fixed V0 scale proposal

- Seven scenario families, named in the Protocol V0, with 64 episodes per family for development mechanics/selection.
- Each family has 16 target episodes and 48 non-target episodes (25% target prevalence by episode); each target episode contains one hidden target event. The balanced synthetic composition is for controlled mechanism comparison and is not an estimate of social-news prevalence.
- 256 observation ticks per episode; tick duration is 1 second nominal, with predeclared irregular gaps represented explicitly.
- 16 opaque feature groups; up to 64 opaque signal keys per episode; intensity is an integer in `[0, 1000]`.
- One fixed mixture has equal family weight for macro reporting. Counts and scenario parameters are not adjusted after observing any controller result.
- Each policy receives exactly 32 development configuration evaluations over the same complete 448-episode development set; the maximum ROUTE count is 8/256 ticks per episode, policy CPU allowance is 100 ms/episode, peak policy RSS is 64 MiB, and execution is single-core.
- Proposed development seed namespace: `0xD1160000` through `0xD11601FF`, mapped by stable family/index order. These seeds are proposal values for S20, not currently generated data.
- Locked seed namespace is generated only after independent review and protocol freeze, using evaluator-held secret seed material with a public commitment recorded before controller freeze. It remains unavailable to contestants until the authorized locked run.

## Scenario construction

Each scenario is built from a scenario-independent background process plus a target/non-target schedule. Signal keys are opaque and episode-local. Observation generation never serializes `target`, `importance`, `event_id`, family labels, or future event timing into the observable tape.

1. **Repetition:** common non-target keys recur with varied multiplicity; a target may be absent or occur under a separate hidden schedule.
2. **Weak accumulation:** target episodes emit 3–8 low-intensity precursor observations over 8–32 ticks; any one precursor is insufficient under the evaluator rule, while their causal accumulation reaches a predeclared evidence threshold. Matched non-target episodes emit similar but non-accumulating decoys.
3. **Re-novelty:** an initially active key becomes quiet for 32–96 ticks, then changes intensity/pattern; paired non-target reappearances retain the old pattern.
4. **Sudden change:** target episodes have a single high-intensity novel change; non-target episodes include equally salient but uncorrelated bursts.
5. **High-volume noise:** 4–16 keys produce independent noisy pulses at declared rates, including high-activity non-target runs.
6. **Missing/irregular:** drop 0–30% of scheduled observations and insert declared 2–20 tick gaps; target evidence remains assessable from the emitted prefix only.
7. **Misleading bursts:** non-target bursts match target-like volume/intensity; paired target episodes use quieter evidence. This prevents activity volume from serving as a hidden answer key.

The target proportion, family weights, ranges above, causal sufficiency rule, and decoy pairing seed map must be frozen before S20 generation. The ranges are fixed proposal bounds, not post-result tuning ranges. For each family, the 16 positive episodes are chosen from the family seed stream before signal generation; the remaining 48 are negative. Within positive episodes, target tick is drawn from a family-declared interval before any signal realization. All negative episodes receive matched decoy patterns where the family calls for them.

## Observable record and hidden sidecar

Observable JSONL records contain only `episode_id` (opaque), `tick`, `elapsed_ticks`, `signal_key` (opaque), `feature_group`, `multiplicity`, `intensity`, `is_exact_repeat`, `is_reappearance_after_silence`, `missing_count`, and `coverage_fraction`. The shared encoder derives history-dependent novelty/repetition features from this causal prefix. Explicit missing rows may contain a missingness flag but no absent event's hidden identity.

Evaluator-only sidecar contains `episode_id`, `scenario_id`, `seed_commitment_id`, target event IDs, target start tick, earliest causally sufficient tick, target class, expected-repetition keys, and nuisance schedule IDs. It is stored separately with access controls in the later S20 layout. No sidecar field is copied into contestant input or debug logs visible to contestants.

## Reproducibility / split rules

- Canonical UTF-8 JSONL, sorted keys, one record per line, integer numeric values only, LF line endings.
- Hash each observable tape and truth sidecar independently with SHA-256; manifest records generator source hash, runtime version, schema version, parameters, and seed namespace.
- Re-generation must match every file hash. A generator change increments the version and requires a new development/locked plan; no silent repair.
- Development and locked seeds, episode IDs, and full parameter combinations are disjoint. Reserve entire combinations of gap rate, signal intensity, repetition interval, and noise rate for locked evaluation.
- Locked data are generated only after protocol review/freeze; D116 has no locked files, labels, or benchmark outputs.
- Fixtures, if later added, are mechanics-only (serialization, reset, causality, deterministic replay); they cannot be used to select controller thresholds or report effectiveness.
