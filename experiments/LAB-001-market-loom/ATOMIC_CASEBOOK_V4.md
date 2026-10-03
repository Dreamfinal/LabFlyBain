# Atomic casebook registry — D-067

2026-10-04 Asia/Bangkok. Evaluation artifacts live under the canonical external
workspace `artifacts/atomic-shadow-v4/`. Raw development news stays external.
This registry and evaluator are evaluation paths; neither is an extractor input.

| Version | Artifact | Cases / identity groups | Casebook SHA256 | Freeze-manifest SHA256 |
|---|---|---|---|---|
| atomic-casebook-v1-d067 | d067-casebook-v1/casebook.json | 57 / 11 | e46e7022dfd9b8d8cd29aed1ae4da036ea03777eb8b938ddd139b4f23584aa06 | 2144ca31fa3c9ca731f894f0defa014944c6eb0cd15215eded4093eec6783c86 |
| atomic-casebook-v2-d067 | d067-casebook-v2/casebook.json | 66 / 11 | 51c78fcb986a98595807f80640a351238f647766b0a6fbee29c54f67e5d39e22 | fdd935d5a8520775e088c8bb2bd0f8b5ad60d61880c0737a62fb3f8fa8b5db4d |

V1 froze at 2026-10-03T20:28:01.736098+00:00 with clean source86baef2,
before any quantity implementation. V2 froze at
2026-10-03T20:53:55.998924+00:00 before the next source edit, explicitly from
the uncommitted first quantity stage (source SHA2e8699a21cfb2c213a0ee6ae30fd1cf3a1ad41db7328f9e82bd5171e45173eee).
Neither casebook freeze qualifies or freezes an extractor.

Every case has required permitted facts and required abstentions, a closed
no-extra-facts/quantities judgment, rationale, dated adjudication, raw fields,
actor/alias config and family IDs. All eleven gate families have positive
controls; empty extraction cannot pass them. Minimal/near-miss pairs cover
financial versus stock movement, headcount versus year, clauses/catalysts,
joint actors versus separately bound actors, sentiment, conditional/guide
language, publisher rewrites and deliberately similar identity separations.
Positive merge/update groups include typed intended common-event evidence;
actor/metric/date equality alone is insufficient. Unknown-session controls
require abstaining from definitive merge.

V1 contains 51 literal quantity spans. V2 retains its expected fact sets and
adds nine controls and ten quantities, prompted by real shadow observations:
`over 10%` lost a magnitude bound and `$2.66/Month` lost its denominator.
The dated revision also specifies exact normalization/unit rules and local
clause spans, including ticker annotations. V2 has 61 quantity expectations.
All author revisions, reviews and pre-edit source snapshots remain external.
IDs, judgments, rationales and hashes are immutable after freeze; corrections
or extensions require a new version and dated rationale. Never adjust a frozen
expected result to obtain a passing test.

The pinned [casebook evaluator](atomic_casebook_probe_v4.py) checks required
facts, extra facts, quantities matched by literal span rather than list order,
exact quantity fields/rules/clauses, literal provenance, fact/source references,
unique IDs and direction bindings. Prose abstention entailment still requires
review. Identity checks are provisional diagnostics and explicitly do not
constitute B qualification. Arguments to the extractor contain only raw title,
raw record ID, raw observation time and actor/alias config, never evaluation IDs
or judgments. Unit tests check this boundary and reject fabricated output.

Run only with a fresh name (existing paths are rejected):

```text
python -X utf8 experiments/LAB-001-market-loom/atomic_casebook_probe_v4.py --name <fresh-name>
python -X utf8 experiments/LAB-001-market-loom/atomic_probe_v4.py measure --name <fresh-name> --sample-name d065-sample1
```

The current evaluator pins v2 hashes; prior v1 evaluator/output snapshots are
preserved. These are shadow evaluations, not contestant replays. The real-news
probe has a CPython-open matrix-read audit, which does not cover OS/native reads.

See [D-067 journal](../../journal/2026-10-04-d067-atomic-casebook-quantity.md),
[gate criteria](ATOMIC_QUALIFICATION_V4.md) and
[assessment ledger](ATOMIC_QUALIFICATION_GATE_V4.json). All classes remain
PARTIAL or UNSUPPORTED; no semantic scopes are allowed, no extractor is
qualified/frozen, and no mechanism work or full Code/Fly replay is enabled.
