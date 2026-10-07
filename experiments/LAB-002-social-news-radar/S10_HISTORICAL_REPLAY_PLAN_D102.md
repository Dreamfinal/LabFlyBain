# D-102 — LAB-002 historical-replay-first S10 replan

Date: 2026-10-07, Asia/Bangkok.

Status: **S10 / LAB_READY / UNFROZEN**.

This replan does not discard D-094 through D-101. Those checkpoints remain valid
development evidence for source transport, causal folding, replay determinism,
clustering failure modes, judging limitations and reference-supply problems.

The strategic change is:

> **Live is for testing the pipe. Historical sealed replay is the primary scientific arena for testing story detection.**

LAB-002 no longer depends on waiting for useful future posts before it can make
scientific progress.

## 1. Why the strategy changes

D-100/D-101 prove that a bounded live Jetstream connection can pass the local
source-health proposal, but the sealed two-issuer primary frame produced zero
cards and zero ROUTE stories. A valid empty interval cannot answer Story Recall,
story fragmentation, reference workload or Code-vs-Fly quality.

Causality does not require wall-clock waiting. It requires that a contestant see
only evidence available up to each historical event.

Current Jetstream v2 provides a sealed full-network archive, monotonic sequence
numbers, witness timestamps and bounded snapshot replay. A historical event
stream is therefore a valid causal arena when replayed in sequence order without
future access.

Official references checked 2026-10-07:
- https://github.com/bluesky-social/jetstream/blob/main/docs/README.md
- https://github.com/bluesky-social/jetstream/blob/main/options.go

The zero-dollar rule remains binding and public archive access must still be
verified before freeze.
## 2. Two separate source roles

### Live health lane

Purpose only:
- connection/availability;
- reconnect/resume mechanics;
- cursor handling;
- local storage/durability boundaries;
- archive-to-live seam if later needed.

D-101 already provides one 1,200-second local source-health PASS at 99.8222%
full-wall connected coverage. Future live runs are not the default way to obtain
newsroom-quality labels.

### Historical scientific lane

Primary S10 quality arena:
- Jetstream sealed archive;
- sequence-bounded snapshot replay;
- historical event order preserved;
- causal create/update/delete and required account/sync markers folded;
- no live tail required for a fixed backtest;
- no mutable current AppView response used to reconstruct historical content.

Do not use the legacy v1 websocket lookback as the scientific 48-hour archive.

## 3. Historical causal clock

Historical replay changes the experiment clock.

For archive events:
- ordering/resume identity = Jetstream monotonic sequence;
- first-observed causal time = archived witnessedAt;
- display/provider time = time / legacy time_us metadata only;
- local download/replay time = performance measurement only.

This supersedes the development-only live rule that used local
received_monotonic_ns as story time. That clock remains valid for transport
instrumentation but cannot represent when a downloaded historical event was
originally observable.

Prefix-causality rule:

> At historical sequence N, preprocessing, Code, Fly and reference snapshots may
> use only replay state produced from events at or before N.

No future post, edit, deletion, quote hydration, label or outcome may alter the
state visible at N.
## 4. Anti-cherry-pick window rule

Historical archives make it easy to select a convenient news-heavy period after
looking. That is forbidden.

### D-102 feasibility window

The first historical feasibility run uses **one deterministic recent fully
sealed 48-hour window**.

Before semantic labels are opened:
1. query and pin the archive sealed tip;
2. define T_end from the latest fully sealed witness boundary available at
   declaration time;
3. define T_start = T_end minus 48 hours;
4. resolve and pin the sequence range covering that witness-time interval;
5. record host/version, planner responses, sequence bounds, witness bounds,
   filters and hashes;
6. only then materialize semantic/reference packets.

Do not search several windows and select the one with the best news density,
reference count or clustering score.

The D-102 48-hour window becomes permanently development-only once opened. It
can never become locked evaluation data.

## 5. Development/locked discipline

The 48-hour feasibility run answers:
- can archive replay be reproduced causally;
- does the business/reference surface have enough useful supply;
- what is actual reference workload;
- what are cluster precision and story fragmentation together;
- is at least 30 unique ROUTE stories in a practical fixed duration plausible.

It does not create a locked Code/Fly result.

Before S20, Protocol V1 must freeze a deterministic rule for disjoint historical
development and locked windows. Locked sequence/time bounds are sealed before
contestant outcomes or locked labels are opened. Any interval used to tune
source filters, clustering, labels, Code or Fly is forever development-only.

If a locked interval later has too few ROUTE stories, report
underpowered/inconclusive. Do not extend or replace it after outcomes are seen.
## 6. Reference-supply strategy

D-101 showed that two official issuer DIDs can be scientifically clean but empty.
D-098 showed that arbitrary root-domain links can be noisy affiliate traffic.

D-102 therefore does not bind the final reference frame to either extreme.

Before semantic labeling, run **label-free metadata supply sizing** on the fixed
48-hour historical window for predeclared business surfaces such as:
- official issuer DIDs;
- predeclared financial/news source DIDs;
- vetted issuer-owned disclosure endpoints;
- a separately reported third-party residual lane.

Candidate surfaces may be compared only using:
- event/card counts;
- distinct DIDs;
- no-link/link/revision counts;
- storage/replay volume;
- deterministic metadata.

They may not be selected using ROUTE labels, story quality, clustering score,
Code/Fly output or future outcomes.

Propose the smallest business-relevant, reproducible surface that plausibly
produces enough reference stories inside the review budget.

## 7. Clustering under historical replay

D-101 clustering precision is 0.8413685602720745 versus the unchanged 0.90
proposal. Shared recurring form/radio/live URLs remain a known false-merge class.

Do not keep tuning pair precision on previously labeled data.

For the D-102 historical feasibility window:
1. predeclare low-risk structural URL/navigation repair before new labels;
2. replay the new 48-hour development window;
3. create an independent scoped reference story set;
4. measure both within-cluster same-story precision and reference-story
   fragmentation/coverage.

A clusterer that gets high pair precision merely by producing almost all
singletons is not ready.

Current proposals remain:
- pair precision >= 0.90;
- reference-story fragmentation <= 0.20.
## 8. What historical replay replaces

Historical replay replaces:
- waiting for useful posts;
- short live intervals as the primary story-quality dataset;
- the assumption that first-observed causal evidence must be captured by us live.

It does not replace:
- live collector health tests;
- hidden blind reference work;
- development/locked isolation;
- source/legal/zero-dollar verification;
- deterministic hashes/replay evidence;
- leakage checks;
- a strong Code baseline;
- fair Code/Fly input equivalence.

## 9. Speed-up is allowed

A 48-hour historical stream does not need 48 wall-clock hours to execute.

Replay may run as fast as the machine allows provided:
- events remain in historical sequence order;
- temporal features use historical causal time, not CPU wall time;
- time-dependent scheduler/deadline semantics use a declared simulated
  historical clock;
- wall/CPU/RAM are measured separately as compute cost.

Thus 48 historical hours may be replayed in minutes without future leakage.

## 10. Exact next S10 block

Do not start Code/Fly yet.

Next coherent block:
1. implement/validate Jetstream v2 sealed-archive snapshot access separately
   from the existing live collector;
2. prove bounded archive snapshot replay and hash reproducibility on a small slice;
3. pin the deterministic recent-48h feasibility sequence/witness window before
   labels;
4. materialize that fixed 48h development-only window;
5. run label-free business-surface supply sizing;
6. propose the smallest useful reference surface using metadata/workload only;
7. predeclare structural cluster repairs;
8. build a blind scoped story reference;
9. measure cluster precision + story fragmentation/coverage + reference workload;
10. decide whether source/cluster/reference/duration are ready to freeze.

Only after independent review may Protocol V1 freeze and S10 -> S20 be considered.

## 11. Explicit non-goals

Do not:
- implement/tune Code Radar or Fly Radar;
- run Code vs Fly;
- open locked evaluation;
- lower the 0.90 / 0.20 proposals;
- choose a news-rich historical interval after inspection;
- use future hydration/current AppView state;
- use paid historical APIs or embeddings;
- add many social sources;
- retune archived A5.

This is a strategy replan inside S10, not a reset of LAB-002.
