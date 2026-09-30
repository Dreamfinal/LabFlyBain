# Tests

The S20 integrity suite uses Python `unittest` and has no third-party dependency.

Run:

```
set PYTHONPATH=src&& python -m unittest discover -s tests -v
```

Coverage includes:
- frozen source/config pins;
- exact 12-feature schema order;
- chronological split isolation;
- SEC acceptance timestamp normalization;
- qualifying 8-K rules and six-hour event merging;
- ticker/CIK ambiguity handling;
- deterministic universe ranking;
- causal feature ordering / future-leakage guard;
- duplicate clustering behavior;
- raw-file SHA-256 calculation.

These are harness/integrity tests only, not benchmark results.
