# D-113 — Retrospective feasibility and Protocol V0 proposal

Date: 2026-10-09, Asia/Bangkok
Base: `9b6caf3bf2ea2722bf5638ee536d18950cf112eb`
State before/after: LAB-002 S10 / LAB_READY / UNFROZEN. A5 remains S99 archived.

## Intent

Perform the D112-authorized bounded source/provenance feasibility for retained
D099-D101 evidence and D108 mechanics, inspect no more than two $0 external
historical social-data candidates if needed, grade evidence, specify future
leakage masks, draft a natural small-frame screening protocol, and return a
GO/NO_GO recommendation. Do not start the experiment.

## Files changed

- Added `experiments/LAB-002-social-news-radar/S10_RETROSPECTIVE_FEASIBILITY_D113.md`.
- Added `experiments/LAB-002-social-news-radar/S10_SCREENING_PROTOCOL_V0_D113.md`.
- Added `experiments/LAB-002-social-news-radar/manifests/d113-retrospective-feasibility/evidence.json`.
- Added this journal and a D113 checkpoint manifest.
- Appended D-113 to `DECISIONS.md` and updated `current_state.md`.
- No runtime, implementation, test, schema, raw-data, or A5 artifact changed.

## Evidence inspected

Read repository `AGENTS.md`, `current_state.md`, `ROADMAP.md`,
`STATE_MACHINE.md`, `LAB_CHARTER.md`, `DECISIONS.md`, `HANDOFF_PROTOCOL.md`,
D112 plan/JSON/journal/checkpoint, D099/D100/D101 reports and manifests,
D106-D111 reports/reviews, and D108 source/evidence manifests. Verified
external retained D099/D100 raw frame/envelope file sizes and parsed structural
metadata in read-only mode; did not inspect semantic label packets, hidden
maps, predictions, or label contents.

Measured raw structure:

- D099: 107,867 Jetstream rows; 102,607 creates, 33 updates, 4,668 deletes,
  559 non-post/unrecognized rows; 41,446 DIDs; frames 76,139,862 B and
  envelopes 60,647,609 B. Local receive UTC/monotonic fields exist on every
  envelope, local sequence is contiguous and monotonic nondecreasing. Bounded
  local A-grade prefix only; upstream completeness unknown and no fsync.
- D100: 101,583 rows; 97,572 creates, 19 updates, 3,397 deletes, 595
  non-post/unrecognized rows; 38,271 DIDs; frames 71,939,798 B and envelopes
  57,165,783 B. Same local-clock caveat. D101 reports 28,757 scored English
  cards but zero primary cards / ROUTE stories. D100 `createdAt` deviates from
  provider time by up to about 347 days earlier and 2.2 days later.
- D108: 4 requests, 8 observations, 20 item IDs, 22 presentations, one
  mechanical route; 53,704 response bytes and 60,102-byte tape. B-grade
  bounded requests with unknown inter-request gaps; Reuters-only mechanics.

External candidates screened (two only):

1. Hugging Face `lukeslp/bsky-firehose-anonymized-dec-2025` revision `ba6a661`:
   published 101,040 rows / 43,998 author hashes over Dec 2–25, 2025, 29.1 MB,
   CC-BY-4.0 uploader declaration, deletion contact. Grade C. Underlying
   individual post rights, completeness, inclusion method, and natural sample
   neutrality remain unresolved. No download made.
2. Zenodo v3 `10.5281/zenodo.14669616`: published 235M posts / over 4M users,
   22 GB, history visible through about Apr 30, 2024 and restricted to users
   active before Mar 21, 2024; timestamps coarsened and removal requests
   supported, but record License is blank. Grade C. No download made.

Local FlyWire v783 documentation identifies a real whole-brain LIF mechanism
based on FAFB v783 and Shiu et al. (2024), but states the dataset is CC BY-NC-SA
4.0. There is no established news-text transduction, and commercial use rights
for this project are unresolved. A5 was not touched.

## Decision and limits

**NO_GO for starting experiment / freeze readiness.** Neither source clears
rights, provenance/completeness and blind natural-frame gates. ROUTE prevalence
and human judge load are unknown. Existing A-grade tapes are development-only
because the reference material was previously judged and reviewed; D101's
large event count cannot establish quality supply. Protocol V0 is a proposal
only. The 42-day capture remains non-default.

No social content was downloaded; no labels opened; no Code/Fly was implemented,
tuned, or benchmarked; no protocol was frozen; no S20, prospective capture,
access-control bypass, or A5 retune occurred. Unrelated untracked assets
`docs/`, `third_party/`, `translations/`, and
`journal/2026-10-06-s40-b5-technical-vr-smoke.md` were preserved and excluded.

## Next action

Commit/push this coherent S10 checkpoint, then request independent Rex/GPT
review of the D113 report, evidence and protocol. Owner then decides whether to
stop or return to S10 for specific source-rights/sampling clearance. No S20
until a separate protocol freeze is accepted.
