# A5-Fly contestant research — proposal v1

Date: 2026-10-04 (Asia/Bangkok). Checkpoint: D-071, under D-070.
Status: **RESEARCH PROPOSAL / NOT APPROVED / NOT FROZEN**. State: **S10**.
Base: `277af43b09bd80038d89e3e0dfac163f9008a631`.

## Recommendation

**Outcome A: an independently justified executable model exists.** Propose
`A5-Fly-AL2020`: the antennal-lobe negative-image model of Shen, Dasgupta and
Navlakha (2020), in a paper-equation edition. Its attribution must be
**published Drosophila circuit-derived reduced model**, not FlyWire connectome
simulation, not the existing LPLC2 contestant, and not biological proof of
newsroom habituation advantage.

This is eligibility for a protocol proposal, not a completed reproduction or
owner adoption. A5 remains unfrozen. The owner's A5 revision R2 correction is
binding: adding adaptation to frozen LPLC2 v3.1 would create a new engineered
mechanism. R2 was not committed at the base checkpoint; this document records
its relevant boundaries without inventing an approved prior protocol.

Selection criteria were evidence of stimulus-dependent attenuation and recovery,
an explicit update law, bounded causal state, inspectable reproduction material,
and a symmetric input contract. No LabFlyBain evaluation outcomes were used.
The review is a bounded literature search, not proof that all possible models
have been exhausted.

## Evidence and alternative candidates

Sources below were accessed 2026-10-04. Research papers and author repositories
are primary sources; functional experiments are distinguished from modeling.

| Candidate | Biological evidence | Published/model evidence | Assessment for this A5 proposal |
|---|---|---|---|
| Antennal lobe, inhibitory LN1→PN | Das et al. report odor-selective short/long-term habituation, spontaneous recovery, and causal requirements involving local inhibitory neurons and PN receptors. | Shen et al. provide an explicit reversible negative-image algorithm and author code. | Preferred reduced model; biological support does not make its exact plasticity equation a measured synaptic law. |
| Mushroom body α′3, KC/DAN/MBON | Hattori et al. show stimulus-specific repetition suppression, response to another odor, and recovery after rest. | Dasgupta et al. formalize novelty using sparse tags and changing KC→MBON weights. | Credible alternative model family; its time-sensitive version uses presentation-driven recovery and needs an explicit silence/clock specification. No official implementation was located in this review. |
| Giant Fiber habituation preparation | Engel and Wu show frequency dependence, spontaneous recovery and air-puff dishabituation in the escape pathway. | Augustin et al. supply an executable conductance model for escape latency. | The latency model does not establish a habituation mechanism for the pinned LPLC2→DNp01 projection. Do not merge these findings into an A5 contestant by inference. |
| Light-off jump model, Boon et al. (2026) | Individual fly jump data support attenuation and recovery. | A scalar internal-state model, behavioral parameters and public analysis code are available. | Executable temporal comparator, but scalar stimulation has no established representation of changed stimulus components. Adding identity-specific states would be a separate extension. |

Primary references supporting the table:

- [Das et al. (2011), Plasticity of local GABAergic interneurons drives olfactory habituation](https://pmc.ncbi.nlm.nih.gov/articles/PMC3169145/).
- [Shen et al. (2020), Habituation as a neural algorithm for online odor discrimination](https://pmc.ncbi.nlm.nih.gov/articles/PMC7275754/), DOI `10.1073/pnas.1915252117`; [author PDF](https://navlakhalab.net/pubs/pnas2020.pdf).
- [Hattori et al. (2017), Representations of Novelty and Familiarity in a Mushroom Body Compartment](https://pubmed.ncbi.nlm.nih.gov/28502772/); [author full text](https://columbia.edu/cu/neurotheory/Larry/HattoriCell17.pdf).
- [Dasgupta et al. (2018), A neural data structure for novelty detection](https://pmc.ncbi.nlm.nih.gov/articles/PMC6304992/).
- [Engel and Wu (1996), Altered Habituation of an Identified Escape Circuit in Drosophila Memory Mutants](https://pmc.ncbi.nlm.nih.gov/articles/PMC6579151/).
- [Augustin et al. (2019), A Computational Model of the Escape Response Latency in the Giant Fiber System](https://www.eneuro.org/content/6/2/ENEURO.0423-18.2019); [ModelDB source](https://github.com/ModelDBRepository/245415).
- [Boon et al. (2026), Dynamical modeling of individual sensory reactivity and habituation learning](https://doi.org/10.1073/pnas.2524738123); [author repository](https://github.com/mattsmart/fly-jump-pnas).

The α′3 family also has later evidence for postsynaptic involvement in familiarity
memory: [Pribbenow et al. (2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9733945/).
It cautions against presenting the 2018 weight algorithm as a complete molecular
account. It does not invalidate that algorithm as a declared reduced model, and
does not validate the AL2020 parameters.

## Three attribution layers for the preferred model

**Biological/circuit evidence:** olfactory sensory inputs, projection neurons and
inhibitory local neurons form the relevant antennal-lobe circuit; experimental
habituation/recovery supports studying inhibitory plasticity. No new connectome
extraction, neuron-ID manifest or measured LN1→PN weight dataset was established
here. Das et al.'s experiments motivate the circuit mechanism; they do not pin
every modeled connection or recovery constant.

**Published dynamics:** the proposed edition retains the 2020 model's
single normalized LN1 abstraction, nonnegative PN response and inhibitory-weight
update, followed by its PN→KC expansion and sparsification:

\[
x_t=[s_t-w_t]_+,\qquad
w_{t+1}=(1-\beta)w_t+\alpha x_t,\qquad w_0=0.
\]

The reference settings are `alpha=0.05`, `beta=0.01`, 24 input channels,
1,000 KCs, three binary PN inputs per KC, KC threshold 10, and top 5% nonzero
KC activity with ties retained. Nonblank sensory vectors have mean 10.
The authors explicitly acknowledge that their exact LN1→PN potentiation rule
lacks direct experimental confirmation. See the paper's Methods, equations
1–4 and Fig. 2; these settings are a proposed import, not a LabFlyBain freeze.

**Engineering required by LabFlyBain:** structured-event-to-channel mapping,
normalization edge cases, discrete clock, numerical implementation, output
readout, ROUTE threshold and scheduler adapter. Each must have a separate
specification. None is biological/connectome evidence.

## Analytical implications, not experiment results

The following are deductions from the imported recurrence; no model was run:

- For a constant nonnegative vector, starting at zero, inhibitory weights tend
  to `alpha/(alpha+beta) * s = 5/6 * s`; PN response tends to `s/6`.
  Do not require zero PN response or change beta to manufacture suppression.
- During explicit zero-input ticks, `w` decays by `(1-beta)` each tick.
  After `g` blank ticks, the remaining weight is `0.99^g * w_before_gap`.
  A wall-clock gap with no state advancement is not this model's recovery.
- A new component can respond where its excitation exceeds learned inhibition.
  This is not a guarantee that every change, decrease, actor switch or new
  numerical fact will create a large response.
- Response to a different pattern, spontaneous recovery of the old pattern,
  and dishabituation of the old pattern after an intervening stimulus are
  different tests. This model supplies no general surprise-triggered reset.

These limitations remain evaluation targets. Do not drop unfavorable change
families after observing results.

## Symmetric SensoryEventV1 and allowed engineering boundary

`SensoryEventV1` is still provisional. A fair model-compatible contract is
feasible: the first characterization can expose the same current 24-channel
nonnegative sensory vector to Code and Fly, with sequence/time and transport
provenance. Structured synthetic vectors are engineering stimuli, not real
olfactory measurements or automatically meaningful newsroom facts.

For an event-token variant, both receive the same primitive actor/type/object/
direction/magnitude facts and the same stateless channel encoder specification.
The encoder must be frozen before calibration and cannot compute familiarity,
episode matching, changed-fact flags, material novelty or answers. The final
mapping is unresolved; this proposal does not fabricate it from the old market
feature projection. A vector-first characterization is the recommended proposal,
not an automatic narrowing of a previously approved semantic arena.

Freeze these boundaries:

- Deliver byte-equivalent permitted events in identical order. Both have access
  to the same deterministic normalization, dictionaries and missingness policy.
  Labels, family IDs, train/evaluation flags, repetition counts and novelty
  answers stay outside runtime input. Stable record IDs are transport only.
- Prefer an explicitly supplied common fixed tick clock. One tick means one
  recurrence update. Blank ticks are visible zero-input ticks; unknown/missing
  measurements are not silently converted to absence. Do not apply the author
  notebook's 50 exposures privately inside one event.
- Keep one global `w` vector per independent run. Reset only at predeclared run
  boundaries. No episode-keyed traces, per-actor habituation banks, TTL cache,
  novelty multipliers or label-conditioned resets. Such additions require a
  separately attributed engineered contestant.
- If normalization subtracts the current vector minimum and fixes its mean,
  proportional intensity changes can disappear and uniform vectors are
  degenerate. Freeze handling and measure these failures; do not add an
  amplitude detector to Fly and attribute it to this model.
- A concrete proposed engineering response is `r_t=sum(x_t)/(24*10)` before
  updating weights. Retain the full PN vector and KC tag as diagnostics.
  This linear readout is not a measured MBON alerting law. Freeze a request
  threshold on development only; no materiality/duplicate rules in the readout.
- Separate intrinsic response, request, granted/denied slot and delivery. Budget
  decisions cannot modify `w`, intrinsic response or the pre-budget request.
  Denied correct requests are delivery losses, not habituation misses.
- Define a bounded strong Code baseline once, allowing temporal statistics and
  two-sided change detection on the same sensory data. Equal resource ceilings
  do not require identical algorithms. No restriction designed to make Code
  weaker than a reasonable adaptive baseline; no post-evaluation retuning.

Fairness is therefore **feasible but not yet frozen**. Materially new news can
remain undetectable after encoding; neither input equality nor sensory novelty
establishes semantic dedup competence.

## Reproduction feasibility and source audit

The [author repository at the inspected commit](https://github.com/aspen-shen/Habituation-as-a-neural-algorithm-for-online-odor-discrimination/tree/daf4cc9a02d87d4293ccb2a77cdaf85b328325dd)
contains `utils.py` and `habituation_model.ipynb`. Static inspection confirms the
weight recurrence and reference parameter settings. No source was executed.
The notebook identifies Python 3.7.4, imports numerical/plotting libraries, and
expects an external Hallem CSV that is not in its two-file tree. Dependency
versions are unpinned; GitHub reports no license and the tree has no license
file. Reading the source is not permission to redistribute it.

Static caveats in [pinned utils.py](https://raw.githubusercontent.com/aspen-shen/Habituation-as-a-neural-algorithm-for-online-odor-discrimination/daf4cc9a02d87d4293ccb2a77cdaf85b328325dd/utils.py):
`get_KC_tag` excludes zero activations; `get_KC_binary` can set all entries to one
when its quantile threshold is zero. The code excludes activity equal to the
rectification threshold, whereas the paper includes equality. `habituate`
mutates its input weight array. Declare the paper equations and nonzero-tag rule
authoritative for the proposed edition; do not silently claim byte-equivalent
reproduction of every notebook figure or repair/vend code in this session.

The paper-equation model can be independently implemented with bounded numeric
state; it does not require a whole-brain simulator. Persistent plastic state is
24 weights; the static sparse KC matrix has 3,000 selected inputs. Arithmetic
cost scales with channels and selected inputs, plus KC selection. These are
structural estimates, not measured CPU/RAM/latency claims. Pin matrix-generation
procedure, runtime, precision and tie behavior, then retain generated matrix
bytes/hash before paired execution. The model is more than analogy, but local
reproducibility remains **unverified until permitted later implementation**.

Full-paper PDF and author source snapshots are retained externally at
`artifacts/a5-fly-research-d071/` in the canonical TopTeam workspace. The main
paper describes supplemental recovery results; the supplemental PDF was not
successfully inspected here and is not claimed as independently reproduced.

| External snapshot | SHA-256 |
|---|---|
| shen2020-paper.pdf | `486c9568efda5fd8f7b9c932e71db6c6e8b2995bd3e073633246478825e31d98` |
| shen2020-utils.py | `4e67dffcdcae5a87f477790867ec1fbf948f9927eff3cab316c581fd6e85c001` |
| shen2020-notebook.ipynb | `455ef2feeacd53172ce580b42deccf95b4426c213c8aa9d2d52f7079b2c71d88` |

## Reference controls and attribution

Existing frozen LPLC2→DNp01 v3.1 remains an optional reference/negative control:
127 direct edges / 1,177 synapses, GF aggregates 495/682, and `state_decay=0.0`.
Its topology is biological evidence; its market projection, gains, normalization
and state recurrence are engineering. At this operating point its recurrence
has no cross-tick persistence. Do not modify it, rebrand it as AL2020, or treat
its old feature interface as automatically compatible with SensoryEventV1.
Any reference adapter must be frozen and disclosed; changing upstream features
can change response even when the circuit core is memoryless.

`A5-Engineered` remains a separate, unimplemented proposal category. Task-added
traces, episode memory and recovery policies belong there. It is neither evidence
for biological Fly capability nor a silently added third contestant.

## What must freeze before A5 implementation

1. Owner adoption of the published reduced-model meaning and exact edition;
   distinguish model characterization from newsroom semantic novelty.
2. SensoryEventV1 fields, dimensions, channel semantics, encoder/normalizer,
   zero/uniform/unknown policies and causal clock.
3. Model equations/parameters, numerical rules, static KC topology generation,
   seed set, initial state and reset boundaries; no task-added plasticity.
4. Engineering readout/request and scheduler rules, plus separate intrinsic,
   requested and delivered metrics.
5. One bounded strong Code definition and calibration cycle; optional control
   adapters and any combination policy, without contestant ambiguity.
6. Development/locked streams, label/materiality rules, source provenance and
   independent adjudication. Include overlap, decreases, amplitude changes,
   nuisance changes, gaps and cross-stream interference rather than only easy
   novel-channel additions. Keep all previous A5 numerical proposals provisional.
7. Attention/state/time ceilings, complete state accounting, seeds, metrics and
   numeric go/no-go/negative/inconclusive interpretation.
8. Reproduction acceptance plan: equation fidelity, causality and future paired
   resource accounting; approved source-reuse route and required data provenance.

If the owner requires an actual pinned connectome rather than a published reduced
model, this proposal does not meet that meaning: park A5 and propose **A2 fixed
attention budget** using the present frozen controller with a disclosed shared
input adapter. A2 would characterize selection under a fixed budget, with no
assumption of biological attention competition or habituation. It also requires
protocol freeze; this document authorizes no implementation in either arena.

## Checkpoint boundary

No contestant code/config, harness, data generator, tests or benchmark changed or
ran. No comparative advantage, semantic dedup result or local reproduction is
claimed. S10, paused Code/EventGraph angle work and paused Luna remain in force.
Next action is owner review of this concrete candidate and continued protocol
freeze work, not execution.
