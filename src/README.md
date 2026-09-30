# Source

S20 acquisition/normalization harness for LAB-001 lives in `src/labflybain/`.

The harness is intentionally stdlib-only on the current machine and implements:
- resumable FNSPID download + SHA-256 verification;
- streaming FNSPID CSV normalization into local SQLite without article bodies;
- SEC ticker/submission/complete-filing acquisition with fair-access throttling;
- qualifying 8-K extraction and header-level `ACCEPTANCE-DATETIME` verification;
- deterministic issuer-universe selection;
- causal 5-minute 12-feature construction;
- chronological split assignment and manifests.

Run commands with `PYTHONPATH=src python -m labflybain.cli ...`.

No benchmark/model training is implemented or authorized in S20.
