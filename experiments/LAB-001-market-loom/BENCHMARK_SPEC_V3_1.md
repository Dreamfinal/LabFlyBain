# LAB-001 Protocol v3.1 — Local Holdout Benchmark Specification

## Status

Frozen in S60 before holdout detector execution.

This is the **cheap-detector tranche** of Protocol v3.1:
- CODE-STRONG versus FLY-BIO on the untouched historical holdout;
- semantic LLM-everything / Code→LLM / Fly→LLM paths remain a later tranche;
- no full FlyBrain business verdict may be issued from the local tranche alone.

## Pinned inputs

Dataset manifest:
- SHA-256 `229ca1045bf1c6b16051950d400549710daf6811c46fda729c7aeea41577e9ab`

Blind reference labels:
- SHA-256 `1edaf4fc8e3e762a4937a93dacff3fb1f6eb6d935c5076eacdd58f36df940642`

CODE-STRONG freeze:
- SHA-256 `5e2de8d45e899bd6e60be0e3a6eca258c94f5f4b6022620020ab2d8407b6c8bc`
- selected kind: CODE_CUSUM
- parameters are read verbatim from the pinned artifact.

FLY-BIO freeze:
- SHA-256 `6fd09918a5ede81d14c278e4abe895afa4af5e66eba9894f2d4a2de3b559b19d`
- topology manifest and global parameters are read verbatim from the pinned artifact.

## Equivalent holdout field

Both systems receive:
- the exact same 10 issuers;
- the exact same 32 holdout 15-minute ticks per issuer;
- the exact same development-fitted scaling;
- the same six causal numeric features;
- the same deterministic active-tick definition.

Neither system receives:
- headline text;
- ticker/company identity as a semantic input;
- SEC anchors;
- market prices/returns;
- future records;
- holdout reference labels as detector input.

CODE-CUSUM and FLY-BIO may have different internal state equations by design.

## Frozen outputs

A ROUTE is counted only when the frozen detector routes an active tick.

Story matching uses the already-frozen Protocol-v3.1 rule:
- same issuer;
- from 30 minutes before earliest-investigable tick;
- through 60 minutes after last-support tick.

No threshold or parameter may change after holdout metrics are visible.

## Metrics

Quality:
- reference-story recall;
- WRITE-story recall;
- route count/fraction;
- active-route fraction;
- reference-negative routes;
- negative routes per 100 active ticks;
- median first-route offset.

Time:
- mean local decision ms/tick;
- p95 local decision ms/tick.

Compute proxy:
- process CPU ms per 1,000 ticks under the same local sequential timing loop.

## Execution discipline

S60:
- dry-run only on tuning to prove equivalent row counts, schema, frozen hashes, and instrumentation.

S70:
- load holdout features and frozen labels once;
- execute both frozen cheap detectors;
- write raw/result manifest;
- do not retune.

The semantic LLM tranche is not silently imputed. If unavailable, the experiment remains partially RUNNING rather than pretending a full Cost-Time-Quality verdict exists.
