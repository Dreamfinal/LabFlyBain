# D108 — One-source browser environment mechanics proof

Date: 2026-10-07, Asia/Bangkok.
Base: `26f2ee4327b4713b7f0296d91fc9429cc87fb908` (D107).
State before/after: **LAB-002 S10 / LAB_READY / UNFROZEN**. A5 remains S99.

## Intent and authorized boundary

Execute the owner's D108 Stage 0 block: at most three current production-relevant
surface reviews, one selected $0 source, preliminary versioned observation/action
schemas and equal budgets, tiny mechanics-only capture/replay, report and stop.
Repository startup/mandatory files, D107 plans/journal/checkpoint and D106 negative
history report/checkpoint were read. The investigator completed the full cumulative
DECISIONS log after noticing earlier output truncation. D107/current_state explicitly
override stale historical checklist wording in older ROADMAP sections.

## Source declaration

Reviewed Bluesky public author feed, X official timelines/API and Reddit official
listings/API only. Chose the public Reuters author feed on Bluesky before content;
domain DNS and public profile metadata bind reuters.com to
did:plc:jbvnehrrdqoulco4rf5gxg5r. X paid reads conflict with $0; Reddit commercial
access agreement/entitlement remains unqualified. Free authorized credentials are
not forbidden in general; this proof needs none. No X/Reddit data requests,
signup/key/billing, source substitution or access-control workaround occurred.

## Implementation and correction evidence

Added d108-http-v0.1 schemas, predeclared plan, HTTP adapter and synthetic tests.
All public logical targets must be observed, coordinate actions rejected, source
capture allowlisted to Reuters DID. Fixed-position actions carry no news selection.
ROUTE writes a local queue with no LLM call.

Internal reviewer identified absent failed-request tape events, runtime schema
enforcement and START field validation. Fixed before capture: terminal error rows,
complete failure-byte accounting, strict runtime schema with sanitized errors,
exact START fields. A subsequent actor allowlist issue was fixed before capture;
declaration records source/handle and replay verifies script/both schema pins.
13 mechanics tests pass. This is internal technical review, not Rex/GPT approval.
An initial existing-suite invocation omitted PYTHONPATH and had an import error;
the documented PYTHONPATH=src invocation passed all 89, without implementation edits.
An earlier FT-domain TXT lookup yielded NXDOMAIN; no FT posts were acquired.

## Accepted run and evidence

Exactly one live capture d108-capture-1, no retry/replacement. Preflight precedes
declaration which precedes request 1. Four public GETs returned 200. The 8 observations
execute START, SKIP, OPEN, EXPAND, BACK, BACK, NEXT, ROUTE with 7 public actions,
22 acquired presentations and 20 native IDs. All observations contain 53 item occurrences
when repeated cached windows are counted. Expansion returned root only: 0 additional
reply items, so nonempty live thread extraction remains unproved.

Capture-loop wall 2.8783269999548793s, process CPU 0.15625s, launch wall 3.3868753s,
peak working set 40,390,656B, raw responses 53,704B and tape 60,102B. Errors/retries 0.
Capture-loop excludes interpreter/import/declaration startup; launch includes startup
and shell overhead. Process CPU is descriptive/host quantized, not comparative proof.

Two fresh offline replay processes exactly reproduce observation, chain and tape
hashes. A third audit forbids HTTP transport, checks first <= evidence <= step clocks,
strict monotonic steps, first-observed stable IDs, cached BACK bytes, schema/pins and
declaration chronology. Raw responses/tape/route packet stay outside Git and LLM context.
No semantic post content was read to select source, actions or outputs.

## Reproduction and handoff

Read experiments/LAB-002-social-news-radar/S10_BROWSER_ENVIRONMENT_FEASIBILITY_D108.md,
browser-environment-plan-d108.json and manifests/d108-browser-environment/checkpoint.json.
Source/external catalogs provide byte counts and SHA-256 pins for retained originals.
Root caught one X-timeline documentation catalog hash transcription error while
finalizing. Preserved original manifest/body and retained a separate correction
receipt, with actual SHA-256 independently checked by three tools. No refetch or
social tape change; source catalog discloses both original and corrected values.
Replay the original external capture; new current feed fetches are not reproductions.

Stay S10/UNFROZEN and request fresh independent Rex/GPT review before any Stage 1/controller
calibration. No benchmark, labels, Code/Fly implementation/tuning, multi-source adapter,
Protocol freeze, S20, locked data or A5 work. Provider-global completeness, sustained health,
story supply, commercial reuse and branchable Stage 2 world remain open.

Unrelated original docs/, translations/, third_party/ and VR smoke journal are preserved
and excluded. Existing src/, tests/social_radar/, requirements, Protocol V1 draft and
all earlier experiment evidence remain unchanged.
