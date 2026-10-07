# D-103 — LAB-002 no-oracle News Value replan

Date: 2026-10-07, Asia/Bangkok.
Base: 77f8ade2602f36b4684697cfa809dc780d41ad3b (D-102).
State before/after: **S10 / LAB_READY / UNFROZEN**.
A5 remains S99 archived.

## Intent

Owner corrected a planning drift: LAB-002 exists to let a cheap radar decide
which social stories deserve expensive LLM attention. Giving Code/Fly an
LLM-derived News Value or semantic relevance score before the radar would solve
part of the target task upstream and would not represent the intended product.

D-103 therefore makes the no-oracle production boundary explicit.

## Startup

Repository mandatory startup files and D-102/D-101 evidence were reviewed.
At start:
- local HEAD = origin/main =
  77f8ade2602f36b4684697cfa809dc780d41ad3b;
- divergence = 0/0;
- unrelated untracked docs/, third_party/, translations/, and the VR smoke
  journal remain present and excluded.

## Decision

News Value theory is retained, but only as hidden development/reference truth and
diagnostic taxonomy. It is not a runtime feature or scalar supplied to contestants.

Production-like path:
causal social evidence -> deterministic cheap preprocessing/encoding -> Code/Fly
radar -> shortlist -> LLM/editor.

Code and Fly must receive identical evidence-only inputs. Candidate evidence may
include temporal counts plus deterministic sparse representations of observed
source identity, text tokens, URL host/path structure, and native repost/quote
relations. No LLM, pretrained semantic embedding, answer-like editorial score,
future outcome, or hidden label may appear before the radar output.

The prior EWMA/CUSUM-only Code candidate is reopened as an S10 design question
because it may be too weak for evidence-level newsworthiness selection. Protocol
V1 must freeze a strong bounded cheap Code family and equivalent Fly input
contract before S20.

No answer-assisted News Value ablation is planned. The same production-like
locked run will report high-attention/low-value suppression and
low-attention/high-value capture as diagnostics beside Story Recall vs Workload.

## D-102 preserved

Historical-replay-first remains the execution strategy. Archive access,
deterministic replay, the fixed recent fully sealed 48h development-only window,
label-free supply sizing, clustering repair, and joint precision/fragmentation
work remain prerequisites.

Before semantic reference labels are opened, the evidence-only encoder candidate
and News Value rubric must also be pinned.

## Scope

This checkpoint is planning/documentation only:
- no runtime/clustering implementation;
- no archive download;
- no Code/Fly implementation or tuning;
- no labels opened;
- no locked evaluation;
- no protocol freeze or S20 transition.

## Exact next action

Codex should execute the D-103/D-102 S10 block: prove bounded public zero-dollar
archive replay first, pin/materialize the deterministic 48h development window,
size the reference surface label-free, predeclare clustering repair plus the
evidence-only encoder and News Value rubric, then build/measure the blind scoped
reference. Return for independent freeze-readiness review before Code/Fly
calibration.

## Files changed

Created:
- experiments/LAB-002-social-news-radar/S10_NEWS_VALUE_NO_ORACLE_REPLAN_D103.md
- experiments/LAB-002-social-news-radar/news-value-no-oracle-plan-d103.json
- journal/2026-10-07-d103-news-value-no-oracle-replan.md
- experiments/LAB-002-social-news-radar/manifests/d103-news-value-no-oracle-replan/checkpoint.json

Amended:
- ROADMAP.md
- current_state.md
- DECISIONS.md
- experiments/LAB-002-social-news-radar/S10_PLAN_V0.md
- experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md
- experiments/LAB-002-social-news-radar/protocol-v1-draft.json

## QA before checkpoint

- both D-103/protocol JSON documents parse successfully with Python json.tool;
- git diff --check PASS;
- social-radar suite PASS: **89 passed, 11 subtests passed**;
- the bridge-default Python lacked pytest, so the final test run used the
  already-installed Hermes pytest executable; this was an environment invocation
  issue, not a test failure;
- unrelated untracked docs/, third_party/, translations/, and the VR smoke
  journal remained outside D-103.

No runtime code or labels were changed.
