# D-111 — Rex/GPT independent review of D-110 Stage-1 design

Date: 2026-10-09, Asia/Bangkok.
Reviewed: 7678545b64962a1d9718a32037ac57a268358c5a.
Accepted base: b1b89c6793244ca9e1968572f8a238ec4610941a.

**Verdict: ACCEPT D-110 as S10 DESIGN PROPOSAL ONLY.**
**Experiment and Protocol V1 freeze readiness: NOT ACCEPTED.**
LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99.

## 1. Independent scope and evidence

Reviewed the D109->D110 one-commit diff, D110 report, complete 534-line
proposal, 389-line machine-readable plan, journal, evidence/verification and
checkpoint. Read the active repo entry/state/roadmap/charter/lifecycle and
relevant prior D107-D109 evidence.

The supplied D110-review-bundle.zip passes CRC. Its ten tracked entries
match the corresponding repository bytes; REVIEW_METADATA.json is a
standalone bundle document. All nine D110 checkpoint size/SHA-256 artifact
pins match local tracked files, and the separately pinned external source
feasibility report matches its size and SHA-256.

D110 is documentation-only; no runtime, schema or prior Code/Fly implementation
was edited. The accepted old 13 mechanics/89 social-radar test counts were
not rerun by D110 and are not represented as new Stage-1 results.
## 2. What D-110 gets right

- Describes one **scoped watchlist estimand**, not all Bluesky, all social
  media or newsroom-wide recall.
- Proposes four lanes of six author feeds each (news, reporters, officials,
  community), with identity-directory selection before feed content/labels.
- Requires one identical causal presentation tape for strong Code and Fly;
  Stage 1 is SKIP/ROUTE only. No unsupported alternate OPEN/EXPAND path.
- Preserves single-source stories and an independent human-blind reference,
  prefix-only earliest ROUTE time and reference_story_id independent of
  contestant rows/clusters.
- Keeps D103 no-oracle behavior: no pre-ROUTE LLM, semantic embedding, News
  Value scalar, future hydration or hidden reference field.
- Counts gross repeated attempts plus common-cache net dispatch and input
  tokens, with real browser/executor/encoder/controller overhead counted.
- Declares prospective dev/embargo/locked discipline, one primary comparison,
  independent underpower disposition and no post-hoc hybrid/slice rescue.

These are design strengths, not a performance result.

## 3. G1: Author roster and business remit remain unverified

The exact 24 DIDs have not been selected or approved. Four dated owner/editor
directories, professional/official identity evidence, geographic/beat coverage
and general-community membership are proposed, not established. SHA-256 DID
sorting is reproducible once the input directories are fixed; it does not
remove directory-selection bias or prove sufficient newsworthy story supply.
Reuters remains a narrow publisher lane, not a universal social benchmark.

No content-based author replacement or post-outcome scope adjustment is allowed.
## 4. G2/G3: Rights, rate and mixed-lane mechanics remain open

Official Bluesky docs support public unauthenticated read endpoints and
recommend a cached public AppView host, but do not publish a numeric rate
entitlement for this proposed polling cadence. Public access does not itself
grant third-party commercial republication rights. Retention, deletion
compliance, sustained availability and rate failure behavior need an owner-
accepted plan before extended capture.

D108 captures only one hard-coded Reuters actor. D110's proposed 24-lane
scheduler, cross-lane first-observed identity, per-slot provenance and native
repost/reposter representation are not implemented or proven by D108.
Synthetic no-network mechanics should independently test these facts.

## 5. G4: Supply, statistical power and human labor are critical blockers

The plan's ceiling is 6,912 requests / 69,120 presentations per day.
Across seven development plus 28 locked days, its presentation ceiling is
2,419,200 rows, before the embargo. This is a ceiling, not observed volume.
Two full independent human annotation passes plus adjudication could be
prohibitively costly without evidence on unique revisions, duplicate
projection, per-packet time and editorial capacity.

The predeclared 3,200 observed definite ROUTE-story planning target in
28 locked days implies about 114 distinct ROUTE stories/day. Neither the
identity directories nor the four-request D108 proof can establish that
supply, especially with independently merged story identities.
The 1,600 effective-story requirement derives from a proposed discordance
q=0.02 and 1pp noninferiority margin; q and family/day design effect have not
been measured. Twenty-four populated UTC days need not mean 24 independent
blocks when 2-/4-day resampling and continuing story families are involved.
D110 correctly treats these as assumptions and has an underpower gate, but
before authorizing a long capture they require explicit feasibility work.

A label-free metadata preflight can measure identity, polling, unique
URI/version volume and rough annotation workload; it **cannot establish ROUTE
story supply**. If materiality prevalence remains too uncertain, a separately
declared development-only blind reference pilot would need independent owner
approval and permanent exclusion from locked evaluation. Do not use the
prospective locked window itself to fix a failed forecast.

## 6. G5: Algorithm/payload freeze inputs are incomplete

Exact shared encoder layout, parser/runtime, Code candidate grid, Fly
mechanism/provenance/transduction, downstream prompt, tokenizer/vocabulary
and resource measurement contracts remain unpinned. The 35%-quota rule makes
>=65% reduction in gross route attempts versus uncapped Route-All a consequence
of the quota (up to rounding), NOT evidence of model discrimination by itself.
The real paired claim must also pass recall, net dispatch, both token metrics,
latency and resource gates versus strong Code.

D110's single primary Fly benefit threshold is deliberately strict. Its
attainability cannot be inferred without plausible story/judge/day supply.
Numeric gates remain proposals; D111 does not weaken or freeze them.
## 7. Decision and authorized next action

**Accept D110 as a design-level response to D109, not experimental readiness.**
G1-G5 stay OPEN. D111 supplies independent design review for G6, but it is
not owner authorization of all other gates, Protocol V1 freeze or S20.

Authorize at most **D112 S10 metadata/rights/synthetic feasibility planning**:
1. Prepare finite, provenance-backed directory candidates by N/R/O/C lane;
   inspect DID/profile/domain/professional identity metadata only. Do not use
   posts, engagement or quality labels to choose sources. Return roster
   candidates for owner/editor approval, not a secretly frozen 24-DID roster.
2. Prepare source-rights, retention/deletion, public-rate and $0 acquisition
   applicability matrix; explicitly state unknowns rather than assigning PDS
   quotas to public AppView.
3. Define/test synthetic 24-lane scheduler and shared causal-tape fixtures,
   including native repost slot/reposter attribution, cross-lane duplicates,
   missing/empty slots, UTC-day resets and nonsemantic route budgets. Do not
   fetch posts or run a Stage-1 benchmark.
4. Produce a feasibility envelope for observed versions/presentations,
   storage, judge-hours and power; separate arithmetic upper bounds from
   actual measured rates and unknown ROUTE prevalence. Flag if a predeclared
   development-only blinded reference pilot would be required.
5. Return unresolved owner choices and a stop/go recommendation; no full
   42-day capture based only on the unmeasured 24-author proposal.

No social-content capture, semantic labels, Code/Fly implementation/tuning,
locked dataset, Stage-2 navigation, multi-source adapter, Protocol freeze,
S20 transition, A5 retuning or claim of Fly success is authorized by D111.
