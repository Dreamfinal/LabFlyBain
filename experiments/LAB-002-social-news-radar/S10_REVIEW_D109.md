# D-109 — Independent D-108 Browser Environment review

Date: 2026-10-08, Asia/Bangkok.
Reviewed: b3f432c459c28460f5486d754788b5f0b4cb5d57 (D-108).
Base: 26f2ee4327b4713b7f0296d91fc9429cc87fb908 (D-107).

**Verdict: ACCEPT D-108 as bounded Stage-0 HTTP mechanics evidence.**
**Authorize only a separate S10 Stage-1 protocol-design block (D-110).**

LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99.
No Protocol V1 freeze, S20 transition, controller implementation, tuning,
labels, locked evaluation, benchmark or Stage-2 active-navigation execution.

## 1. Scope and independent evidence

Reviewed the exact D-107 to D-108 one-commit diff and D-108 report, checkpoint,
schemas, HTTP mechanics script, unit tests, source and external catalogs and
retained first-observed capture.

The only D-108 changes are scoped planning/evidence and standalone mechanics
adapter/tests; prior radar implementation, Protocol V1, A5 and historical
checkpoint evidence were not retuned.

The reviewed environment is a public Bluesky AppView HTTP author-feed adapter
for Reuters, not a rendered browser / DOM / graphical navigation attestation.
This satisfies D-107 Stage-0 HTTP executor scope, not a full-browser claim.
## 2. Independent reproduction

With the pinned CPython 3.14 runtime, a fresh offline replay of the preserved
D-108 development-only capture returned:

- PASS, observations=8, events=8;
- no replay network requests;
- observation SHA-256 b84b5fee17d420fa22ad1b24c5ab4e0ccefa2b685d9174a797794141e29d467b;
- final chain SHA-256 18fb299982db5766b10937fbf9335e22b7f5868c3fca90d5d380c01c92efabfc;
- tape SHA-256 dbc25d786d9f7535ce83ab1f8cdbf68730e121d9c636213cf969f6dce75f7227.

Fresh tests:
- 13/13 browser mechanics unittest PASS;
- 89/89 existing social-radar regression unittest PASS.

Independent exact-byte audits:
- 13/13 D-108 repository artifact pins PASS;
- 52/52 external evidence pins PASS;
- all four standalone request receipts match the tape-embedded receipts;
- observation sequence, first-observed/evidence/step clock ordering and cached
  BACK snapshot restoration PASS.

All content/hashes were checked locally, not inferred merely from Codex claims.
Raw post text, route packets and source bodies were not copied into Git or the
review narrative.
## 3. Source and catalog integrity

Only the predeclared Reuters author feed was captured. Published publisher
identity was bound to an author DID/handle in the D-108 declaration; no account
credentials, payment or bypass were used in the bounded proof.

The D-108 source catalog discloses one original X-document hash transcription
error. Independent review confirmed original claimed hash does NOT match the
retained X document, while the separately recorded corrected SHA-256 DOES match
the retained bytes. The correction receipt is retained and pinned. This is a
document-provenance limitation, not an error in the Reuters observation tape.

The external artifact catalog and repository artifact pins independently passed.
Do not describe the original uncorrected X-source hash as passing.

## 4. Causal and action boundary

Accepted:
- local availability begins at full HTTP response receipt, never backdated to
  source createdAt or AppView indexedAt;
- first-observed item identity and earlier cached snapshots are preserved;
- action targets are constrained to currently observed items;
- action and resource budgets are bounded and checked;
- ROUTE creates only a mechanical local queue packet, not an LLM call;
- no semantic News Value score or embedding is introduced before ROUTE.

One bounded successful script used four HTTP 200 requests, eight observations,
seven public actions, twenty stable post IDs and twenty-two acquired visible
presentations, with zero recorded errors/retries.

The measured 2.878s capture-loop wall, 0.15625s process CPU and 38.5 MiB peak
working set are descriptive Stage-0 measurements only, not production-scale or
Code/Fly comparative performance claims.
## 5. Material limits — not Stage-0 failures

1. The feed is a narrow news-publisher lane. It cannot establish a business-valid
   mixed social discovery universe, negative/noise supply, independent reference
   story denominator or market-news recall.
2. The recorded tape covers one predetermined path; it cannot fairly replay
   alternate OPEN/EXPAND/NEXT branches from a different policy. Stage-2
   counterfactual/branchable-world fairness remains unproven.
3. Thread expansion returned only the root; nonempty reply extraction, sustained
   provider coverage and multi-turn exploration remain unproven.
4. An HTTP API view is not evidence of a rendered browser/DOM session. Cached
   AppView metadata can lag native event publication. Only locally observed
   prefixes are reproducible.
5. Commercial reuse/republication rights and sustained provider quota/uptime
   are not established by a bounded public read.
6. The source catalog correction is disclosed; full original dynamic-source
   provenance must not be overstated.

These do not invalidate the deliberately small Stage-0 mechanics result.

## 6. D-110 authorized scope — design only

D-110 should remain S10 and produce an auditable Stage-1 protocol proposal:
- a predeclared, business-valid mixed observation/sampling frame on a permitted
  source, with enough plausible ROUTE and non-ROUTE material, not merely the
  Reuters publisher author feed;
- source selection from neutral availability/workload metadata, never from
  favorable hidden labels, case quality or contestant outputs;
- exact eligible decision unit and reference_story_id scope, including singles;
- equivalent recorded causal feed observations for Code/Fly;
- Stage-1 action semantics restricted to replayable attention choices, such as
  SKIP/ROUTE; do not pretend alternate OPEN paths exist on a fixed tape;
- equal budgets, workload denominator, repeated-call accounting and deterministic
  downstream payload/tokenizer;
- independent blind News Value judging, UNCERTAIN handling, reference coverage
  and realistic denominator/power requirements;
- strict dev/locked episode separation, freeze plan and continue/kill gates;
- source rights, rate/coverage assumptions and bounded acquisition feasibility.

Any change to the selected POC frame must be explicitly declared and any
required source mechanics revalidated; do not silently switch platform or
claim broader coverage from the Reuters lane.

No controller code/tuning, semantic labeling, new benchmark, locked evaluation,
Stage-2 navigation, multi-source adapter, Protocol freeze, S20 or A5 retuning in
D-110. Return the design for independent review and owner gate decision.

## 7. Decision

**ACCEPT bounded D-108 Stage-0 evidence; advance to S10 design work only.**

This is not approval of Stage-1 execution or Code/Fly usefulness.
Stage-1 experimental readiness depends on the newly designed mixed-source
reference, causal-exposure fairness and prospective dev/locked protocol.
