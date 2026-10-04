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

## D-068 narrow workforce books and qualified bundle

General D-067 books above remain immutable and unqualified for general semantic
use. Workforce controls are separate versions, evaluated only by
[workforce probe](workforce_scope_probe_v4.py); raw labels/IDs stay external.

| Book | Freeze UTC | Cases / positives / identities | SHA256 |
|---|---|---|---|
| d068-workforce-casebook-v1 | 2026-10-03T22:01:31.367317+00:00 | 89 /27 /10 | 95416eb00dfa016f70e9761657d553578f1d122f78422b83dbe48449d1a171ab |
| d068-workforce-casebook-v2 | 2026-10-03T22:22:33.237608+00:00 | 120 /29 /10 | 2f2fb847a979ee2f7c04fa89a75e5f87261fe0e90958a5eef41b8d2b531f3f3d |

V1 manifest1dda4bb757b539c92b9802ca46a5fc697461c36ebbfdb57bc337e1b98017887e;
v2 manifestae51adf1628ecc78a3d5ece0cca3158092f44b5439b0e8948591e65900d20fbe.
V1 freezes clean746f8df before the new source. V2 freezes dirty41038b source
before wrapper/tail/delimiter corrections. Original89 judgments unchanged,
family positive controls extended. New31 controls do not repair answers.
Each includes closed permitted facts AND required abstentions, rationale,
immutable IDs/rawinputs and literal spans. Same North rawinput intentionally
reused,89cases88records/v2120cases119records;9realcontrols/1realpositive.

Freeze qualified isolated bundle only after review/API guard:
d068-workforce-qualified-bundle1, 2026-10-03T22:38:30.639270+00:00,
manifest SHAe3ff4ab15f73c3d8bf773ac8cb691eaf98f9cfb91bb9d54fcfc422f87d4a9f3c. Bounded A/B/C/D PASS,
source/config/evaluation/interpreterpins and evidence references; general shadow
and unqualified identity diagnostics remain excluded. Current probe qualified2
120closed/10identityPASS, not population precision, semantic discovery or angles.
See [D-068 journal](../../journal/2026-10-04-d068-workforce-supported-scope.md)
and [scope boundaries](WORKFORCE_SCOPE_V4.md). Choose fresh artifact names.

## D-069 isolated Product casebooks and immutable bundle

| Artifact | Freeze UTC | cases/positive/identity | SHA256 |
|---|---|---|---|
| d069-product-casebook-v1 | 2026-10-04T01:37:07.155032+00:00 | 141/43/19 | 11e553a5952e1f63d3d6b0b4f2440361e59397ee7d746942504c1bf20018bec7 |
| d069-product-casebook-v2 | 2026-10-04T01:55:10.725908+00:00 | 329/47/19 | 1d854f88b667b69a5d3e873b2f04080a73391c815109d394e69b9a8c829cb2b3 |

V1 manifest5e9732c8553aeb6faa37745ee5839c2ca30844b13a287498b2a851db7e3d0821;
v2 manifestbed73be582d9561ffea46092b0014b2a02fed4af3166a8b41605511b61c6a71e.
V1 froze before source creation; v2 freezes existing diagnostic source before
capitalized-context/typed-marker corrections. Fourteen v1 identity judgments
are explicitly superseded under NEW IDs/raw marker headlines, dated rationale
and judgment-hash lineage. Old frozen v1 remains historical/unqualified; other
prior judgments remain exact. Cases include permitted AND required abstentions.
Record IDs distinguish synthetic observation controls even when URL is shared.

Product qualified bundle freeze2026-10-04T02:03:52.033531+00:00,
d069-product-qualified-bundle1 manifest
9f3a476784120befe04aa6205223559548c271ae2014816306566ed45cd0af20.
329closed/19identityPASS, actual qualifiedAPI/raw equality,134targetedPASS;
only one real positive in22controls, synthetic identity positives, not precision.
All ten original Workforce-pinned files/evidence exact; original bundle and
seven fresh result files unchanged. Two separate narrow SUPPORTED modules;
generalAtomicFact SHADOW_ONLY, semanticconsumer/candidate/mechanism OFF.
Verify BOTH complete immutable manifests/config seals before reuse.
See [D-069 journal](../../journal/2026-10-04-d069-product-supported-scope.md)
and [Product scope](PRODUCT_SCOPE_V4.md). Never overwrite old trial artifacts.
