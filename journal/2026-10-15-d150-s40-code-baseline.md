# D-150 — S40 Code-32 official DEVELOPMENT run

Date: 2026-10-15 (Asia/Bangkok)
State: S40 / BASELINES_READY
Run plan: committed D149 at `a285a5c`

The single D150 official sweep executed exactly:
- 32 Code configs;
- 448 DEVELOPMENT episodes/config;
- 14,336 fresh AppContainer children;
- one pass only.

The run completed without hard-ceiling failure.

Frozen result:
- winner index 17;
- tuple (250,64,750,16,2048);
- objective 390179/458752 = 0.8505227225167411;
- macro recall 6/7;
- route fraction 1417/114688;
- Code Pareto frontier [9,10,17];
- deterministic selection SHA
  428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e.

Config 19 ties config 17 on exact objective; frozen lower-index tie handling
selects 17.

Resource hard gates:
- max child CPU 0.09375 s <= 0.10000 s;
- max peak RSS 11,067,392 bytes <= 64 MiB;
- one-core/input-consumed/isolation invariants pass.

CPU timer qualification is insufficient for comparative speed claims:
cpu_qualified_episodes total is zero. S60 retains timing-comparison validity.

Independent stdlib-only result audit recomputed tuple order, exact objectives,
winner/tie, frontier, action-hash aggregates, selection hash, resource gates,
post-run DEVELOPMENT pins and run-log sequence. Audit PASS with zero errors.

No Fly or locked data was used. No Code-vs-Fly winner claim exists.

Disposition: **S40 EXIT CANDIDATE**.
Exact next: fresh independent S40 exit review; if accepted, separate owner
decision before S40 -> S50.
