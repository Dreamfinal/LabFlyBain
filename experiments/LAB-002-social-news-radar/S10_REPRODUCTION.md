# Reproduce the D-095 development mechanics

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

On Windows, directory-listing Length can remain stale while a writer holds the
file open. Inspect actual metadata lines or an open file handle before diagnosing
zero event delivery. D-095 records an unnecessary extra West diagnostic caused
by that measurement mistake; original East primary/shadow remain the planned
analysis pair.

## Independent mechanics receipt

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
