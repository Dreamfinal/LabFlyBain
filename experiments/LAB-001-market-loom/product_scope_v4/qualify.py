"""Frozen two-sided product evaluation; labels never enter raw extractor."""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import re
import sys

# Install CLI read audit before project imports. Not an OS/native sandbox.
READS: set[str] = set()
BLOCKED: list[str] = []
def audit(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes)):
        return
    mode, flags = args[1], args[2]
    reading = ((isinstance(mode, str) and ("r" in mode or "+" in mode))
               or (mode is None and flags & (os.O_WRONLY | os.O_RDWR) != os.O_WRONLY))
    if reading:
        path = str(Path(os.fsdecode(args[0])).resolve())
        if "news-matrix-" in path.casefold() or Path(path).name.casefold() == "runtime-prior.json":
            BLOCKED.append(path)
            raise RuntimeError("matrix_product_read_forbidden")
        READS.add(path)
if __name__ == "__main__":
    sys.addaudithook(audit)
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from labflybain import product_scope_v4 as scope
ARTIFACTS = Path(r"C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts")
BASE = ARTIFACTS / "atomic-shadow-v4"
BOOK_SHA = "1d854f88b667b69a5d3e873b2f04080a73391c815109d394e69b9a8c829cb2b3"
MANIFEST_SHA = "bed73be582d9561ffea46092b0014b2a02fed4af3166a8b41605511b61c6a71e"
FEED_SHA = "9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7"
WORKFORCE_BUNDLE_SHA = "e3ff4ab15f73c3d8bf773ac8cb691eaf98f9cfb91bb9d54fcfc422f87d4a9f3c"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(value, output, indent=2, ensure_ascii=False)

def protected_workforce():
    path = BASE / "d068-workforce-qualified-bundle1/freeze-manifest.json"
    if sha(path) != WORKFORCE_BUNDLE_SHA:
        raise ValueError("workforce_bundle_changed")
    expected = load(BASE / "d069-product-preflight1/protected-workforce-source-sha256.json")
    frozen = load(BASE / "d069-product-casebook-v2/freeze-manifest.json")["protected_workforce_source_sha256"]
    if expected != frozen or any(sha(ROOT / name) != value for name, value in frozen.items()):
        raise ValueError("workforce_protected_dependency_changed")
    return frozen

def view(row):
    fact = row.fact
    return {"scope_id": row.scope_id, "extractor_version": row.extractor_version,
            "fact_class": fact.fact_class, "subject": fact.subject, "predicate": fact.predicate,
            "object_text": fact.object_text, "metric": fact.metric, "direction": fact.direction,
            "instrument": fact.instrument, "market_session": fact.market_session,
            "period": fact.period, "phase": row.phase, "phase_rule": row.phase_rule,
            "identity_status": row.identity_status, "category": row.category,
            "bindings": {key: asdict(value) for key, value in fact.bindings.items()},
            "quantities": list(fact.quantities), "evidence_span": fact.evidence_span,
            "identity_attributes": row.identity_attributes}

def evaluate_case(case, extractor=None):
    extractor = extractor or scope.extract_product_direct
    raw = case["raw"]
    rows = extractor(raw["title"], record_id=raw["record_id"], observed_at_utc=raw["observed_at_utc"])
    expected = case["permitted_facts"]
    failures = []
    if len(rows) != len(expected):
        failures.append({"category": "EXTRA_FACT" if len(rows) > len(expected) else "MISSING_PERMITTED_FACT"})
    for row, permitted in zip(rows, expected):
        actual = view(row)
        for key in set(actual) | set(permitted):
            if actual.get(key) != permitted.get(key):
                failures.append({"category": "CLOSED_FIELD_MISMATCH", "field": key})
        fact = row.fact
        for key, evidence in fact.bindings.items():
            if not (0 <= evidence.start < evidence.end <= len(raw["title"])) or raw["title"][evidence.start:evidence.end] != evidence.text:
                failures.append({"category": "NONLITERAL_BINDING", "field": key})
        if (fact.record_id != raw["record_id"] or row.source_title != raw["title"]
                or row.observed_at_utc != raw["observed_at_utc"] or not fact.fact_id
                or fact.evidence_span != raw["title"][fact.span_start:fact.span_end]
                or fact.span_start != permitted["bindings"]["predicate"]["start"]
                or fact.span_end != len(raw["title"]) - int(raw["title"].endswith("."))):
            failures.append({"category": "RAW_PROVENANCE_MISMATCH"})
        if (fact.quantity_evidence or fact.catalyst_spans or fact.context_annotations or
                fact.scope_text is not None or fact.comparison_status is not None or
                fact.context_kind is not None or fact.assertion_status != "HEADLINE_ASSERTED"
                or fact.temporal_phase != row.phase or fact.identity_basis != row.identity_status):
            failures.append({"category": "UNLISTED_ASSERTED_FIELD"})
        def expected_hash(value):
            return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        identity = (expected_hash([scope.SCOPE_ID, permitted["identity_attributes"]])
                    if permitted["identity_status"] == "SUPPORTED_EVENT_SIGNATURE"
                    else expected_hash([scope.SCOPE_ID, fact.fact_id, "UNKNOWN_EPISODE"]))
        if fact.event_identity != identity:
            failures.append({"category": "IDENTITY_HASH_MISMATCH"})
    if len({row.fact.fact_id for row in rows}) != len(rows):
        failures.append({"category": "DUPLICATE_FACT_ID"})
    return {"case_id": case["case_id"], "closed_output_check": "FAIL" if failures else "PASS", "failures": failures}, rows

def evaluate_identity(group, rows):
    pairs = [rows[case_id] for case_id in group["case_ids"]]
    kind = group["expected"]
    link = None
    if all(len(pair) == 1 for pair in pairs) and len(pairs) == 2:
        left, right = (pair[0] for pair in pairs)
        link = scope.product_event_link(left, right)
        same = left.fact.event_identity == right.fact.event_identity
        if kind == "MERGE_VERSIONS":
            ok = (same and link is not None and
                  link.source_fact_ids == (left.fact.fact_id, right.fact.fact_id) and
                  link.source_record_ids == (left.fact.record_id, right.fact.record_id) and
                  link.discriminating_attributes == left.identity_attributes == right.identity_attributes and
                  link.literal_evidence == (left.fact.bindings, right.fact.bindings) and
                  link.link_kind == "SUPPORTED_EVENT_SIGNATURE" and bool(link.derivation_rule))
        else:
            ok = kind in {"SEPARATE", "ABSTAIN_DEFINITIVE_MERGE"} and not same and link is None
    else:
        ok = kind == "REJECT_MISSING_ACTION" and any(not pair for pair in pairs) and any(pair for pair in pairs)
    return {"group_id": group["group_id"], "status": "PASS" if ok else "FAIL",
            "expected": kind, "link": asdict(link) if link else None}

def run(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,100}", name):
        raise ValueError("unsafe_name")
    dest = BASE / name
    if dest.exists():
        raise FileExistsError("artifact_name_exists")
    before = protected_workforce()
    bookpath = BASE / "d069-product-casebook-v2/casebook.json"
    manifestpath = BASE / "d069-product-casebook-v2/freeze-manifest.json"
    if sha(bookpath) != BOOK_SHA or sha(manifestpath) != MANIFEST_SHA:
        raise ValueError("frozen_product_casebook_changed")
    book = load(bookpath)
    results, rows = [], {}
    for case in book["cases"]:
        result, actual = evaluate_case(case)
        results.append(result)
        rows[case["case_id"]] = actual
    identities = [evaluate_identity(group, rows) for group in book["identity_groups"]]
    feed = ARTIFACTS / "raw-news-v4/approved-field-v1/development/feed.jsonl"
    if sha(feed) != FEED_SHA:
        raise ValueError("frozen_feed_changed")
    records = [raw for line in feed.read_text(encoding="utf-8").splitlines() for raw in json.loads(line)["records"]]
    facts = [row for raw in records for row in scope.extract_product_direct(
        raw["title"], record_id=raw["record_id"], observed_at_utc=raw["observed_at_utc"])]
    witness_ids = {case["raw"]["record_id"] for case in book["cases"]
                   if case["raw"]["source"] != "synthetic-product.example" and case["permitted_facts"]}
    allowed = scope._policy_supported(scope._load_policy())
    qualified_results, qualified_rows, qualified_facts = [], {}, []
    if allowed:
        for case in book["cases"]:
            result, actual = evaluate_case(case, scope.extract_qualified_product)
            qualified_results.append(result)
            qualified_rows[case["case_id"]] = actual
        qualified_facts = [row for raw in records for row in scope.extract_qualified_product(
            raw["title"], record_id=raw["record_id"], observed_at_utc=raw["observed_at_utc"])]
    qualified_identities = ([evaluate_identity(group, qualified_rows) for group in book["identity_groups"]] if allowed else [])
    after = protected_workforce()
    summary = {"scope_id": scope.SCOPE_ID, "casebook_sha256": BOOK_SHA, "manifest_sha256": MANIFEST_SHA,
               "closed_case_verdicts": dict(Counter(r["closed_output_check"] for r in results)),
               "failure_categories": dict(Counter(f["category"] for r in results for f in r["failures"])),
               "identity_verdicts": dict(Counter(r["status"] for r in identities)),
               "real_frozen_records": len(book["real_record_ids"]), "real_positive_records": len(witness_ids),
               "raw_diagnostic_records": len(records), "diagnostic_scope_facts": len(facts),
               "unreviewed_emission_record_ids": sorted({row.fact.record_id for row in facts} - witness_ids),
               "qualified_api_allowed": allowed,
               "qualified_api_closed_case_verdicts": dict(Counter(r["closed_output_check"] for r in qualified_results)) if allowed else None,
               "qualified_api_identity_verdicts": dict(Counter(r["status"] for r in qualified_identities)) if allowed else None,
               "qualified_api_raw_matches_diagnostic": [asdict(row) for row in qualified_facts] == [asdict(row) for row in facts] if allowed else None,
               "workforce_protected_files_unchanged": before == after, "workforce_bundle_sha256": WORKFORCE_BUNDLE_SHA,
               "qualification": "PENDING_REVIEW_AND_FREEZE", "global_atomic_stage": "SHADOW_ONLY",
               "semantic_consumer_enabled": False, "candidate_integration": False,
               "mechanism_layer": False, "contestant_replay": False, "matrix_regression": False, "usable_angles": None,
               "limits": "Known development and synthetic frozen controls, one real positive; not human gold/unseen/population precision or accepted unique events."}
    dest.mkdir(exist_ok=False)
    for filename, value in [("case-results.json", results), ("identity-results.json", identities),
                            ("diagnostic-fact-index.json", [asdict(row) for row in facts]),
                            ("qualified-case-results.json", qualified_results), ("qualified-identity-results.json", qualified_identities),
                            ("qualified-fact-index.json", [asdict(row) for row in qualified_facts]),
                            ("protected-workforce-before.json", before), ("protected-workforce-after.json", after), ("summary.json", summary)]:
        save(dest / filename, value)
    names = [scope.FOUNDATION_PATH, scope.SELF_PATH, "src/labflybain/product_scope_v4/policy.json",
             "experiments/LAB-001-market-loom/product_scope_v4/qualify.py"]
    for filename in names:
        target = dest / "source-snapshot" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            output.write((ROOT / filename).read_bytes())
    save(dest / "source-sha256.json", {filename: sha(ROOT / filename) for filename in names})
    return summary

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    summary = run(args.name)
    save(BASE / args.name / "runtime-read-audit.json",
         {"read_paths": sorted(READS), "matrix_read_attempts": BLOCKED, "no_matrix_reads_observed": not BLOCKED,
          "scope": "CPython open after standard-library startup, before project imports; excludes OS/native/programmatic reads."})
    print(json.dumps(summary, indent=2))
