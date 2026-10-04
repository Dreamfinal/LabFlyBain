# Dedup / Novelty Arena Plan v1

Decision: **D-070**
Lifecycle at D-073: **PLANNED / DEFERRED + UNFROZEN; no active canonical state**
Contestants: **Classical Code vs Fly**, plus a deterministic Code+Fly combination.
Luna is paused.

This is the historical D-070 planning proposal, not a frozen/active experiment.
A5 Habituation/Re-novelty is the sole active protocol at canonical S20 under
[D-073 freeze](manifests/a5-protocol-v1-freeze.json). Dedup does not retain an
active S10 alongside A5. Reopening Dedup requires an owner decision and new
protocol work from canonical S10. The candidate contestants and S10 exit work
below are deferred planning, not current execution permissions.

## 1. Business problem

The newsroom separates discovery and writing across agents. Different scouts or
writers can independently discover the same underlying story and spend resources
writing it again.

The real decision is not merely "are these two strings similar?"

> Has the newsroom already seen enough of this event/story that another writer
> slot should be suppressed, or does the incoming item add material new
> information that deserves an UPDATE or NEW_STORY decision?

A system that suppresses too little wastes writing capacity. A system that
suppresses too aggressively can destroy a genuine update or new angle.

## 2. Why Fly is a plausible candidate

This arena tests a behavior closer to habituation/novelty detection than language
reasoning:

- repeated familiar pattern -> reduce response;
- mostly familiar pattern plus material new component -> restore attention;
- maintain a compact temporal memory of what was recently "seen";
- make an online attention decision under bounded state.

This is a hypothesis. D-070 does not assume Fly is better than Code.

## 3. Shared Layer 0

Trivial exact duplicates are not the interesting Fly contest.

A shared deterministic prefilter may remove cases such as:
- identical record/hash;
- identical normalized canonical URL when that is a reliable duplicate;
- byte-identical syndicated payloads when provenance rules permit.

Both contestants then receive the same **gray-zone** items. Exact Layer-0 work is
measured separately and is not credited to Fly or fuzzy Code.

## 4. Decision labels

The frozen adjudication set should distinguish at least:

- `EXACT_DUP`;
- `PARAPHRASE_SAME_EVENT`;
- `SYNDICATED_SAME_EVENT`;
- `SAME_EVENT_NEW_NUMBER`;
- `SAME_EVENT_NEW_CATALYST`;
- `SAME_EVENT_NEW_PHASE`;
- `SAME_TOPIC_DIFFERENT_EVENT`;
- `RELATED_BUT_NEW_ANGLE`;
- `UNRELATED`.

Contestant operational outputs:

- `SUPPRESS` — do not spend a new writer slot;
- `UPDATE` — same underlying story but material new information exists;
- `NEW_STORY` — sufficiently distinct event/story;
- `UNCERTAIN` — abstain/escalate within the fixed protocol.

The label taxonomy and mapping to these actions must be frozen before the locked
run.

## 5. Primary risks

### False Keep

A duplicate is treated as UPDATE/NEW_STORY and another writer spends time on it.

### False Suppress

An actual UPDATE/NEW_STORY is discarded as duplicate.

The business cost of these two errors is asymmetric. D-070 records the asymmetry
but does **not** invent a numeric weight. The owner must freeze the loss weights or
separate go/no-go limits before S20.

## 6. Contestants

### Code dedup baseline

A bounded deterministic/statistical fuzzy baseline operating on the same frozen
sensory fields and story memory. It may use similarity/rules/state declared in the
protocol, but after the development cycle it is frozen.

### Fly novelty controller

A Fly/connectome state receives the same stream and must maintain familiarity /
novelty response without receiving adjudication labels or future information.

### Code+Fly

A deterministic combination policy may use agreement/disagreement, but no Luna.
The policy itself must be frozen before evaluation.

## 7. Input representation

Do not test English comprehension.

Use a shared structured story/event representation derived independently of the
contestants, with only fields allowed by the frozen protocol. Candidate fields:

- actor/entity ids;
- event/action type;
- object/product/instrument;
- phase/status;
- grounded quantities/changes where available;
- source identity/class;
- observation time;
- explicit episode/session when actually evidenced;
- new fact keys / changed dimensions.

Unknown remains unknown. EventGraph may not pre-decide the final duplicate/update
answer or hand contestant relation candidates.

For the first business test, prefer **pre-write dedup**: decide whether to open a
new writer job before prose is produced. Post-draft duplicate QA can be a later
arena.

## 8. Evaluation-set construction

Build a frozen development casebook and a separate locked evaluation set from:

- real known-development news clusters/pairs;
- controlled synthetic/minimal pairs for dangerous edge cases;
- publisher rewrites;
- same-event updates;
- same-topic different events;
- temporally separated episodes;
- duplicate bursts.

An initial design target may be a few hundred adjudicated pairs/clusters, but
**case count is not a success metric** and the final size is frozen before the run.

Every evaluation item needs:
- raw/source references;
- adjudicated label/action;
- rationale;
- evidence showing what is old vs materially new;
- temporal ordering;
- immutable id/hash.

No Luna runtime is needed. Human/owner or independent review may establish the
frozen adjudication, with limitations disclosed.

## 9. Core experiments

### B1 — Paraphrase/syndication suppression

Different wording, same event. Test whether repeated story variants are suppressed
without headline-specific rules.

### B2 — Same event, material update

Add a new number, catalyst, affected party, contradiction, or phase. The system
must avoid suppressing the useful update.

### B3 — Temporal habituation

Send many same-event reports over time, then a genuinely new development.

Measure suppression during repetition and reactivation on the change.

### B4 — Topic overlap without event identity

Keep actor/topic overlap high while changing event identity. This specifically
tests over-suppression.

### B5 — Noise / order stress

Burst duplicates, delay sources, reorder updates, and drop observations.

Measure false suppression and duplicate leakage as the stream degrades.

### B6 — Complementarity

Report cases where Code is correct/Fly wrong, Fly correct/Code wrong, both correct,
both wrong, and whether a deterministic combination improves the tradeoff.

## 10. Metrics

At minimum report:

- duplicate suppression recall;
- duplicate leakage / False Keep;
- UPDATE recall;
- NEW_STORY recall;
- **False Suppress** rate on UPDATE + NEW_STORY;
- precision of SUPPRESS;
- decision latency;
- throughput;
- peak state/memory;
- CPU time;
- Code/Fly overlap and unique-correct cases;
- performance by label family, not only aggregate accuracy.

Do not use text similarity accuracy alone as the business metric.

## 11. Interpretation

This arena is promising for Fly only if, under equal information:

- it suppresses paraphrase/repetition Code leaks **without** an unacceptable
  increase in False Suppress; or
- it restores attention to material updates Code over-suppresses; or
- it achieves similar quality with materially better bounded-state/latency
  behavior; or
- its unique-correct cases make Code+Fly better than Code alone at acceptable
  extra compute.

If strong frozen Code dominates Fly on duplicate leakage, update/new-story safety,
latency, and memory, dedup is not a justified Fly production role.

## 12. S10 exit work

Before implementation/benchmark claims, freeze:

1. Layer-0 exact-dedup boundary;
2. structured story/event input contract;
3. Code/Fly/Code+Fly policies;
4. story-memory and time-window rules;
5. label taxonomy and adjudication set;
6. loss asymmetry / numeric go-no-go criteria;
7. dev/evaluation split and no-tuning rule;
8. resource budgets and measurement harness.

Luna remains out of this arena until the owner explicitly changes D-070.
