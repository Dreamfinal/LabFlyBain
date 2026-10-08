# D-115 — Development causal engineering smoke rights gate

Date: 2026-10-09, Asia/Bangkok  
Base: `daf2b2ab81f3bb90db3485bc6b639196d415c052`  
State: **LAB-002 S10 / LAB_READY / UNFROZEN**; A5 **S99 archived**.  
Decision: **NO_GO before raw post content; no smoke run authorized by available rights evidence.**

## Scope and stop point

The requested D115 work was a DEV-only mechanics diagnostic on retained D099/D100 data. The first required gate was to establish permissible internal processing, retention/deletion handling, and a Fly mechanism whose license fits this commercial newsroom project before reading raw post content. That gate did not pass on the available record. This checkpoint therefore stops at rights/provenance review.

No D099/D100 raw post text, raw record bodies, labels, or hidden reference material were opened for this D115 work. No slice was selected; no social-content-derived encoder, Code policy, or Fly policy was written or run; no replay, route trace, resource measurement, or human labeling was performed. No test suite was added or run. This is a rights-gate NO_GO, not an engineering failure or a conclusion about Fly capability.

## Evidence and disposition

| Gate | Evidence available without opening raw post content | D115 disposition |
|---|---|---|
| Internal processing right | D113 records no legal clearance and says public stream access did not establish commercial redistribution rights. Current Bluesky Terms say users retain ownership and grant Bluesky a limited license for specified service purposes; the reviewed Terms do not establish a license from each author to this project for private commercial research processing. | **UNRESOLVED — FAIL CLOSED** |
| Retention and deletion | Bluesky Terms state that it cannot control all downstream AT Protocol services and complete network deletion may not always be possible. D099/D100 are locally retained event tapes; D113 describes historical create/update/delete operations and retained payload versions. No project-specific retention schedule, deletion-request intake, response SLA, purge procedure, or evidence that previously captured payloads can be reconciled to later deletions was found in the reviewed D099/D100/D113/D114 record. | **UNRESOLVED — FAIL CLOSED** |
| Fly mechanism provenance/license | FlyWire's current public guidance identifies release v783 and a CC BY-NC 4.0 license, which is not qualified for the commercial newsroom use case. D113's local documentation reports CC BY-NC-SA 4.0; both records are non-commercial and do not clear this project. | **Connectome route not qualified** |
| Independent Fly-inspired alternative | A separately authored, bounded temporal novelty/familiarity mechanism could be considered later without importing FlyWire data or code, with explicit provenance and dependency/license inventory. It was not implemented here. | **Potential future route; does not cure the data-rights gate** |
| D099/D100 engineering usefulness | D113/D114 grade these tapes A only for bounded witnessed local prefixes, but development-only and previously reviewed/judged; they are not fresh blind material. D114 explicitly conditions D115 on qualifying internal-use, deletion, and Fly-source rights. | **Not eligible to open under current evidence** |

Primary sources reviewed:

- [Bluesky Terms of Service](https://bsky.social/about/support/tos), last updated 2025-08-14; user-content license and deletion sections.
- [FlyWire citing guidelines](https://flywire.ai/guidelines), which identify public release v783 and CC BY-NC 4.0.
- Repository D113/D114 records: `S10_RETROSPECTIVE_FEASIBILITY_D113.md`, `manifests/d113-retrospective-feasibility/evidence.json`, `S10_REVIEW_D114.md`, and `manifests/d114-rex-review/checkpoint.json`.

This is an evidence qualification decision, not legal advice or a claim that all private analysis is prohibited. The available evidence does not affirmatively establish the rights required by the D115 gate, so raw content was not opened.

## Required boundary and next action

Remain **S10 / UNFROZEN**. Do not enter S20, freeze a protocol, use locked data, retune A5, expand archive search, or start prospective capture. Before any later D115 continuation, obtain a documented project-specific basis for internal processing and a workable retention/deletion procedure for the retained social data. Use a separately authored Fly-inspired controller with no FlyWire/connectome material unless a compatible mechanism license is documented. Re-review the gate before opening any raw post content.

**DEV-only human reference feasibility: NO_GO for D099/D100 under this checkpoint.** The source is not rights-qualified, and prior judgments make it unsuitable as a fresh blind reference. Actual label supply was not assessed in D115 because that would require opening content.

No Story Recall, newsworthiness, quality, Fly advantage, statistical winner, or production claim is made.
