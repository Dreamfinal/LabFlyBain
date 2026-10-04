# A5 Protocol V1 — S20 data path

Authority: exact D-072 blob pinned by D-073 in
`../manifests/a5-protocol-v1-freeze.json`. The original protocol is unchanged.
This package contains no Code/Fly contestant, calibration, scheduler execution,
benchmark, Luna, semantic deduplication or angle-route implementation.

Use CPython 3.14.4, from the repository root, with `src` on `PYTHONPATH`:

```powershell
$env:PYTHONPATH = (Join-Path (Get-Location) "src")
python -m labflybain.a5_v1 verify-protocol
python -m labflybain.a5_v1 build <new-output-directory>
python -m labflybain.a5_v1 validate <output-directory>
python -m labflybain.a5_v1 compare <first-build> <second-build>
```

The CLI checks its interpreter version and binary64 properties. Use the actual
3.14.4 executable rather than assuming `python` selects it. Build requires a new
directory. Failures retain an unsealed output; there is no overwrite, partial
resume, replacement run, fallback seed or protocol repair. A final seal exists
only after the separate validator accepts every expected artifact. Validate
rejects source/config/schema/runtime drift and extra or missing dataset files.
Compare hashes every file from two independently materialized builds.

## Files and exposure boundary

Each split has two directories:

- `contestant/`: only exact `SensoryEventV1-A5` JSONL, 1024 lines per stream.
  Each line has precisely `v,k,kind,q` in that order. Stream filenames are
  orchestration identifiers and are never transmitted in payloads.
- `evaluator/`: raw event vectors, integer microtime arrivals, complete-coverage
  evidence, actual prototypes/onset ledger, prefix history hashes, and one SHA-256
  per exact LF-terminated payload line. These files are evaluator-only.

`split-registry.json` enumerates all 312 dev/832 locked primary runs and 24/64 F11
jitter twins, all four files per stream, sizes and SHA-256 hashes. F13 and jitter
members have controller quality weight zero; F11 regular contributes once. F05
remains a mandatory observable repetition test alongside its raw loss audit.
`dataset-manifest.json` pins the registry, protocol, source/config/schema and
interpreter. `s20-validation.json` reports construction checks, with S30 label/
stable-context/split validation pending. `seal.json` hashes these three files.

`dataset.dev_payloads` yields stored dev line bytes, after seals/clock checks. It
has no locked split argument and yields no metadata or raw evidence. Future
calibration/controller processes must receive only these bytes, with generator,
labels and locked files unavailable to them. This data API is not an OS sandbox;
process isolation and controller byte-equivalence are later state gates.

## Construction semantics

`recipe.py` implements section 5's exact SHA namespace, modulo draws, channel
permutation, tau, all thirteen families and jitter members. Microtime integers
are an exact storage representation of the frozen decimal arrival recipe, not a
new recurrence clock. The builder finalizes one fixed bin per tick, sums all
events without clipping, subtracts the minimum and uses integer largest remainder
normalization with ascending channel tie breaks. It never synthesizes hold time.
Incomplete coverage or an arrival at/after the bin closes produces UNKNOWN.
Known absence is SILENCE; a known event with degenerate encoding remains OBS.

`validator.py` independently writes the SHA recipe and integer normalization
oracle; it does not import the generator/encoder for expected raw/payload values.
It compares every raw record and every payload byte, per-tick/stream hashes,
registry membership, prototypes/distances/prefix hashes, UNKNOWN suffix metadata,
all nuisance bounds and F11 twin bytes. It checks equal complete allowed streams
have equal primary per-tick onset/reappearance/unknown judgments. Raw nuisance/
representation flags do not decide those primary judgments. This is technical
data integrity, not controller outcomes or a proof of performance.

The evaluator ledger retains initial/material/reappearance/unknown accounting,
raw-change/loss/ambiguity evidence, and all unfavorable families. Stable request
eligibility and final label/split validation are explicitly deferred to S30;
there are no stable quality denominators, metrics, thresholds or numeric gate
verdicts in S20. Likewise jitter controller-output invariance, guard ABSTAIN
compliance and arithmetic/runtime cost conformance require later controllers.
