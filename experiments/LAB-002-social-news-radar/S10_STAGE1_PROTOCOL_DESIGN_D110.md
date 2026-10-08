# D-110 — Stage-1 protocol-design report

Date: 2026-10-09, Asia/Bangkok. Accepted base: `b1b89c6793244ca9e1968572f8a238ec4610941a`.
Verdict: **DESIGN DELIVERED; EXPERIMENT NOT READY; independent Rex/GPT review pending.**
LAB-002 stays **S10 / LAB_READY / UNFROZEN**; A5 stays **S99 archived**.

## Proposal and business fit

The [Stage-1 proposal](STAGE1_ATTENTION_PROTOCOL_D110.md) specifies a 24-author
Bluesky watchlist with news, professional, official and general-community lanes,
selected from pinned identity directories before content/labels. It preserves
quiet/single-source discovery and ordinary traffic. It tests a bounded newsroom
watchlist; Reuters alone cannot validate social discovery or newsroom-wide recall.
Roster and supply are not yet observed/approved.

Both contestants get the same causal feed-slot tape and cheap sparse evidence.
Only SKIP/ROUTE is legal; no alternative OPEN/EXPAND outcome is claimed. Strong
Code includes sparse learning and temporal novelty under identical memory/input/
search bounds. Human blinded reference includes every eligible row, independent
story IDs, single sources, uncertain bounds and earliest causal ROUTE evidence.
LLM consumption remains after ROUTE only.

Workload counts gross repeated attempts and net common-cache calls/input tokens;
reference story IDs never suppress queue cost. The primary proposal requires 95%
recall lower bound and 50% workload savings;70% is pilot-worthy evidence. Fly's
one primary comparative gate requires 10pp workload improvement, recall
noninferiority at 1pp and bounded resource/latency regression. No hybrid/slice
rescue. Power is not inferred from 300 stories: planning is>=1,600 effective
ROUTE stories (>=3,200 at assumed design effect2), subject to dev validation.
The7-day dev /7-day embargo /28-day future locked split is fixed before data;
underpower does not allow changing it after outcomes.

## Measured facts, interpretation and unmeasured assumptions

Measured repository facts: remote/local base matches D109; D108 capture is
Reuters-only, one recorded path. `browser_mechanics_d108.py` parameterizes feed
construction but capture rejects actors other than the fixed Reuters DID. The
code has one body/cursor and no multi-lane scheduler/provenance registry. It has
not been changed. D109's accepted13 mechanics/89 radar tests and 52 external
pins are inherited evidence, not new D110 results.

Inference from current official documents: several author lanes can use the
same public `getAuthorFeed` method on the existing platform. This is a proposed
roster/configuration extension, not a new platform adapter. Actual roster
identity, complete repost-slot semantics, rate sustainability, useful news/noise
mix, human review hours and comparative power remain UNKNOWN. A first10 head
poll is a bounded sampled view, not complete platform event history.

No social posts, labels, contestant outputs or locked dataset were opened in
D110. Current official documentation and repository planning/mechanics were
reviewed; one investigator performed read-only source/startup evidence work and
one internal reviewer checked the design. Internal work is not Rex/GPT approval.
The external source report is pinned in the evidence manifest.

## Source feasibility, rights and owner choices

| Issue | Evidence and limit | Required decision |
|---|---|---|
| Same platform/method | Author-feed accepts actor, cursor/limit/filter; public no-auth read is documented | Approve fixed roster/configuration change; revalidate mechanics later |
| Rate and coverage | Public host is cached; no numeric public-AppView quota guarantee; one-page polls miss unobserved inter-poll activity | Approve proposed schedule and measure sustained local slot coverage; no global recall claim |
| Cost | Proposed public GET path needs no paid account/token/trial/credit; local resources and judge labor separate | Keep $0 acquisition binding; approve any amendment explicitly |
| Content rights | Public access does not establish third-party commercial republication rights | Resolve internal retention/deletion/allowed use; later publication needs rights decision |
| Frame supply |24-author mix is a business hypothesis; directory/beat supply and ROUTE story power unproved | Accept scoped watchlist POC or return source/method/$0 decision; no silent substitution |

Official sources checked 2026-10-09 (current web pages, not provider deployment
attestations): [API hosts/auth](https://bsky.network/docs/api-directory/),
[rate limits](https://bsky.network/docs/rate-limits/),
[developer guidelines](https://bsky.network/docs/developer-guidelines/),
[terms](https://bsky.social/about/support/tos),
[author-feed Lexicon](https://github.com/bluesky-social/atproto/blob/main/lexicons/app/bsky/feed/getAuthorFeed.json).
The pinned D108 Lexicon remains historical supporting evidence. Current public
AppView quota/uptime and commercial content license are not established. The
separate PDS3000/5min number must not be used as a public-AppView entitlement.
No X/Reddit requalification or price update was needed: they remain unselected;
using either requires a new owner source/access/cost decision under D109.

## Unresolved gates and next action

G1 roster/directories/remit; G2 rights/$0/rate/storage; G3 separately authorized
metadata/synthetic mechanics revalidation; G4 human reference availability,
power and numeric budgets; G5 exact Code grid/Fly mechanism and schema/encoder/
payload/tokenizer pins; G6 independent Rex/GPT acceptance and later readiness/
freeze/lifecycle approvals. All remain OPEN, not waived by this design.

**Exact next action:** independent Rex/GPT reviews the pushed D110 commit SHA,
this report, proposal, [plan](stage1-attention-plan-d110.json),
[journal](../../journal/2026-10-09-d110-stage1-protocol-design.md) and
[checkpoint](manifests/d110-stage1-protocol/checkpoint.json). Stay S10.
After review, request a separate metadata-only roster/rights/supply-mechanics
prerequisite authorization. No execution, labels, calibration, Stage 2,
multi-source adapter, V1 freeze, S20 or A5 retune is opened here.

## Completion evidence

Documentation/manifest checks only: strict JSON parse/cross-document invariants,
local link/path existence, exact-byte pins, append-only decisions, prior
runtime/test/protocol/A5 unchanged and `git diff --check`. See
[verification](manifests/d110-stage1-protocol/verification.json).
No benchmark or data-quality test is claimed. Existing mechanics/radar tests
are unchanged; the investigator's 13 synthetic mechanics tests are internal
source-path evidence, not Stage-1 validation.
