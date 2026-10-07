# Reproduce the D-095 development mechanics

## D-097 source and clock amendment

The current development collector defaults to canonical unnumbered Jetstream
v1-compatible JSON and cursor resume. Current replay requires an explicit
`--clock-domain received_monotonic_ns` for the repaired first-observed contract.
The D-095 commands and defaults below describe the original historical code;
reproduce its original hashes using the pinned D-095 source snapshot, not current
guarded clustering. `--clock-domain legacy_provider_time_us` is an explicit
diagnostic domain only; it does not restore old clustering code.

Canonical bounded D-097 invocation (new external destinations):

```powershell
$env:PYTHONPATH = "src"
$python = "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe"
& $python -m labflybain.social_radar.collector --output <NEW_EXTERNAL_PRIMARY> --seconds 210 --reconnect-every 60 --retry-backoff 0.2 --resume-field cursor --clock-domain received_monotonic_ns
& $python -m labflybain.social_radar.replay --capture <EXTERNAL_PRIMARY> --shadow <EXTERNAL_SHADOW> --output <NEW_EXTERNAL_REPLAY> --clock-domain received_monotonic_ns
```

Run the shadow concurrently without scheduled reconnect inside the bounded
window. Pin runtime, source and exact config before launch. Network recapture
has different content; deterministic reproduction uses archived frames and
their original monotonic receive metadata. Never hydrate quote context later.
See `S10_REPAIR_PROBE_D097.md` and `manifests/d097-s10-repair/checkpoint.json`
for actual run parameters, receipts and limitations.

Repaired clustering on the immutable historical D-095 archive explicitly uses
its captured local receive clock; it does not claim that archive has cursor:

```powershell
& $python -m labflybain.social_radar.replay --capture <D095_EAST_PRIMARY> --shadow <D095_EAST_SHADOW> --output <NEW_EXTERNAL_REPLAY> --clock-domain received_monotonic_ns --allow-legacy-source-local-clock
```

That diagnostic reports provider-time comparator alignment separately from its
local decision clock. Final D-097 source snapshots, fresh pair-only judge prompts,
schemas, operational replacement and disagreement adjudication are all external
and catalog-pinned. Use the exact final snapshot/config to reproduce the four
content-bearing replay outputs; network recapture cannot reproduce their bytes.

Status: S10 only / not frozen / no radar implementation.

Runtime used: CPython 3.14.4; packages pinned in root requirements-s10.txt.
No package installation was needed on this host. This is a small CLI prototype.

In PowerShell from the canonical repository:

```powershell
$env:PYTHONPATH = "src"
$python = "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe"
& $python -m unittest discover -s tests/social_radar -v
& $python -m labflybain.social_radar.collector --output <NEW_EXTERNAL_ABSOLUTE_DIRECTORY> --seconds 2100 --reconnect-every 300 --retry-backoff 0.2
```

Use a second independent subscription with --reconnect-every 3600 if reproducing
the observed same-source continuity comparator. Collection is prospective;
new live content will differ. Exact reproduction means replay of pinned archived
frames in recorded receive order, not rerunning the network and expecting the
same posts.

Raw acquisition stores exact frame bytes plus offset/hash/receive-time metadata.
The 1 GB bound covers archive payload files (frames, metadata, attempts); the
small manifest is reported separately. Failures preserve incomplete manifests.
Inputs remain local/external and must not be copied into Git.

```powershell
& $python -m labflybain.social_radar.replay --capture <EXTERNAL_PRIMARY> --shadow <EXTERNAL_SHADOW> --output <NEW_EXTERNAL_AUDIT_DIRECTORY>
```

Replay verifies frame/file pins and sequence metadata, folds semantic duplicate
operations, preserves tombstones and stale-operation evidence, then applies
clustering to accepted current-state operations. Stale per-record operations
remain counted/auditable but do not reverse newer state. Source completeness is
UNKNOWN even when the process completes and connected fraction is high.

Development defaults:
- recent lexical window: 1,800 seconds;
- weighted Jaccard threshold: 0.75;
- lexical candidates: at most 64;
- quote/repost observed target, exact text, canonical URL before lexical fallback;
- strong-anchor disagreement isolates a new cluster; it does not rewrite history;
- generic tags alone are not decisive story anchors.

These values have not been frozen or tuned to win a radar comparison.
All contestants and locked evaluation remain unimplemented.

Replay writes content-bearing blind-packets.json, documents.json,
assignments.ndjson and hidden-audit-map.json externally. Judges may read only
the blind packet and rubric. Two independent passes use this schema:

```json
{
  "pairs": [{"audit_id": "opaque pair id", "label": "SAME|DIFFERENT|UNCERTAIN", "reason": "brief reason"}],
  "editorial": [{"audit_id": "opaque editorial id", "label": "ROUTE|WATCH|IGNORE|UNCERTAIN", "reason": "brief reason", "source_type": "original_claim|cited_report|commentary|uncertain"}]
}
```

A pass must contain exactly one label per packet ID. Disagreement is not silently
converted into agreement. Explicit adjudication may contain only disagreement
IDs and must record reasons; otherwise the disagreement stays unresolved.

```powershell
& $python -m labflybain.social_radar.finalize --evidence <EXTERNAL_AUDIT_DIRECTORY> --first <EXTERNAL_PASS_A_JSON> --second <EXTERNAL_PASS_B_JSON> --adjudication <EXTERNAL_ADJUDICATION_JSON>
```

Commit aggregate counts, schemas, manifests, hashes, and code only.
Global reference-story fragmentation and >=30 ROUTE-story sufficiency require
independent reference enumeration; the bounded pair diagnostic cannot certify them.

## D-099 reference-volume and joint-quality development block

Read `S10_DECLARATION_D099.md` and `S10_REFERENCE_QUALITY_D099.md` first.
This does not freeze Protocol V1. Use the D099 checkpoint's source snapshot
and pinned pre-capture issuer manifest, not an unpinned live identity response.
The external issuer-provenance script records metadata-only domain/DID ownership;
network re-resolution may differ and does not reproduce saved evidence bytes.

D099 retains the sealed pre-capture roster and 20 of 28 original response bodies.
Eight originals were overwritten during a later metadata refresh and are not
recoverable, including selected-issuer DNS and corporate-root bytes. See the
checkpoint's provenance-retention receipt. Later replacement responses are
separately pinned and must never be presented as the original prelaunch bytes.
This defect limits ownership-evidence reproduction; it does not change the
sealed author-DID enumeration inputs or restore missing proof bytes.

The fixed new acquisition is 1,200 seconds, 120 seconds excluded warm-up,
canonical cursor, local receive clock and no scheduled reconnect:

```powershell
& $python -m labflybain.social_radar.collector --output <NEW_EXTERNAL_CAPTURE> --seconds 1200 --reconnect-every 86400 --retry-backoff 0.2 --max-events 300000 --max-bytes 1000000000 --resume-field cursor --clock-domain received_monotonic_ns
& $python -m labflybain.social_radar.reference --capture <PINNED_D099_CAPTURE> --issuers <PINNED_PRE_CAPTURE_ISSUER_MANIFEST> --output <NEW_EXTERNAL_REFERENCE> --warmup-seconds 120
& $python -m labflybain.social_radar.replay --capture <PINNED_D099_CAPTURE> --output <NEW_EXTERNAL_REPLAY> --clock-domain received_monotonic_ns
& $python -m labflybain.social_radar.joint --capture <PINNED_D099_CAPTURE> --reference <EXTERNAL_REFERENCE> --replay <EXTERNAL_REPLAY> --output <NEW_EXTERNAL_JOINT>
```

Reference enumeration reads raw envelopes independently of cluster predictions.
Issuer DID membership supplies all primary English creates/distinct revisions;
other authors' company-domain links stay residual. Literal/facet/embed extraction
does not resolve short links. Warm-up primary cards are causal context only.
The primary denominator retains unrepresented revisions/records; no two-account
filter removes them. Empty ROUTE/pair denominators are null, never perfect scores.

`joint` uses fixed D099 seeds, fresh scored create pairs, complete primary cards,
fixed residual cards and sampled causal primary-owned cluster/bucket waste units.
Its blind packet omits predicted IDs/reasons and membership. Its hidden map and
all content stay external. Waste snapshots cap the most recent distinct primary
records at ten and report omissions; complete primary card review is uncapped.
Native-only activity units are included after causal primary ownership.

Repeat raw replay and reference/joint construction in new output directories.
Content outputs must match exactly. Pinned saved passes plus semantic identity/
disagreement adjudication reproduce the aggregate with `joint_finalize`; a new
model judgment is not guaranteed to reproduce saved labels. The external
`run-finalize.py` demonstrates strict complete ID validation and explicit
adjudication. Its source, rubric, packets, saved judgments and timing receipts
are catalog-pinned; hidden model reasoning is not an archived artifact.
Actual automated pass wall times include file/tool overhead and are not human
judge-hours. No contestant or radar waste estimate is made.

No old D095/D097 label scores validate this repair. D099's historical raw volume
diagnostic is metadata-only, separate from the fresh quality interval. Preserve
all prior archives. Upstream completeness and fsync/crash durability remain
unclaimed. The checkpoint stays S10 until a fresh independent review and all
remaining freeze prerequisites are satisfied.

On Windows, directory-listing Length can remain stale while a writer holds the
file open. Inspect actual metadata lines or an open file handle before diagnosing
zero event delivery. D-095 records an unnecessary extra West diagnostic caused
by that measurement mistake; original East primary/shadow remain the planned
analysis pair.

## D100 owner-requested rerun

D100 keeps D099 collector/clustering/reference/joint/finalizer code, fixed issuer
DIDs, rubric and legacy seed/semantic-ID strings unchanged. Read
`S10_DECLARATION_D100.md` and `manifests/d100-rerun/checkpoint.json`.
The selected new capture is identified by `capture-selection.json`; retain every
attempt and report pooled source coverage. If a retry selects a no-drop interval,
that conditional interval is not an unbiased provider availability estimate.
The unchanged >=99% proposal and explicit no-drop condition are separate checks.
Provider WebSocket disconnection does not by itself prove a host Internet outage.

Before capture, D100 seals the complete retained D099 later-refresh identity
snapshot and all28 matching response bodies, preserving their original retrieval
timestamps. These are prelaunch evidence for D100, not a recovery of D099's eight
lost original bodies. The domain/DID roster must equal the original D099 roster.

Use D100's `source-pins.json`, exact metadata manifest and selected raw capture.
The same reference/replay/joint CLI commands above reproduce outputs in new
external directories. Two separate builds must reproduce all ten content
outputs. Saved fresh D100 judgments plus unchanged finalizer reproduce the
aggregate; a new semantic judge may disagree. Strict before-label packet/rubric
pins and actual pass/adjudication timing remain required. No semantic tuning,
locked acquisition or freeze follows from a connection-stable interval.

The external `archive-check.py` accepts `attempt-1` or `attempt-2`; it checks each
completed raw archive's file hashes, offsets, sequence, chain, cursor and highwater.
Its pinned wrapper/script path belongs to D100, while D095's validator below
continues to describe D095 only. Keep all original archives and receipts.

## D095 independent mechanics receipt

The external `validate-live.py` script and its actual receipt are hash-pinned in
the D-095 evidence manifest. It checks the previous-frame chain independently;
the core replay checks frame/file pins and sequence metadata without itself
validating that chain. Rerun the pinned validator with a new receipt path:

```powershell
$stage = "<D095_EXTERNAL_STAGE>"
& $python "$stage/validate-live.py" --repo "." --stage $stage --primary "$stage/primary" --shadow "$stage/shadow" --replay "$stage/audit" --schema "experiments/LAB-002-social-news-radar/raw-event-envelope.schema.json" --launch-pins "$stage/launch-source-pins.json" --receipt "<NEW_EXTERNAL_RECEIPT_PATH>"
```

The validator refuses an existing receipt path. Verify its hash before execution.
The committed checkpoint/catalog identify the exact archived inputs, saved labels,
and receipts. Saved labels plus finalization reproduce the reported audit counts;
new model judgments are not guaranteed to reproduce saved labels.

D-095's final aggregate also adds count-only URL/short-text/exact-text diagnostics,
resource observations and judge-process disclosures to finalizer output. These
additions are individually pinned; they do not alter saved labels or sampling.
