"""Evaluation-only workforce qualification on a frozen two-sided casebook."""
from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = Path(r"C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts")
BASE = ARTIFACTS / "atomic-shadow-v4"
CASEBOOK_SHA = "2f2fb847a979ee2f7c04fa89a75e5f87261fe0e90958a5eef41b8d2b531f3f3d"
MANIFEST_SHA = "ae51adf1628ecc78a3d5ece0cca3158092f44b5439b0e8948591e65900d20fbe"
FEED_SHA = "9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7"
sys.path.insert(0, str(ROOT / "src"))
from labflybain import workforce_scope_v4 as scope

spec = importlib.util.spec_from_file_location("workforce_closed_evaluator", Path(__file__).with_name("atomic_casebook_probe_v4.py"))
closed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(closed)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as output:
        json.dump(value, output, indent=2, ensure_ascii=False)


def evaluate_case(case, extractor=scope.extract_workforce_direct):
    actual = []
    def adapter(title, *, record_id, observed_at_utc, actors, actor_aliases):
        if actors or actor_aliases:
            raise ValueError("workforce_scope_has_no_actor_alias_config")
        rows = extractor(title, record_id=record_id, observed_at_utc=observed_at_utc)
        actual.extend(rows)
        return tuple(row.fact for row in rows)
    result = closed.evaluate_case(case, adapter)
    got = [{"scope_id":row.scope_id, "action_phase":row.action_phase,
            "identity_status":row.identity_status,
            "occurrence_span":asdict(row.occurrence_span) if row.occurrence_span else None} for row in actual]
    if got != case["permitted_scope_fields"]:
        result["failures"].append({"category":"SCOPE_FIELD_MISMATCH","expected":case["permitted_scope_fields"],"actual":got})
    for row, expected, fields in zip(actual, case["permitted_facts"], case["permitted_scope_fields"]):
        q = expected["quantities"][0]
        normal = lambda value: " ".join(value.casefold().split())
        attributes = {"actor":normal(expected["subject"]), "action_family":"direct_headcount_reduction",
                      "quantity":q["normalized_magnitude"], "unit":q["unit"],
                      "comparison_operator":q["comparison_operator"], "period":normal(expected["period"] or ""),
                      "occurrence":normal(fields["occurrence_span"]["text"]) if fields["occurrence_span"] else "",
                      "action_phase":fields["action_phase"]}
        if row.identity_attributes != attributes:
            result["failures"].append({"category":"IDENTITY_ATTRIBUTE_MISMATCH","expected":attributes,"actual":row.identity_attributes})
    result["closed_output_check"] = "PASS" if not result["failures"] else "FAIL"
    result["actual_scope_facts"] = [asdict(row) for row in actual]
    return result, tuple(actual)


def evaluate_identity(group, rows):
    left, right = (rows[cid] for cid in group["case_ids"])
    link = scope.workforce_event_link(left[0], right[0]) if left and right else None
    expected = group["expected"]
    passed = False
    if expected == "REJECT_MISSING_ACTION":
        passed = len(left) == 1 and not right and link is None
    elif len(left) == len(right) == 1:
        equal = left[0].fact.event_identity == right[0].fact.event_identity
        if expected == "MERGE_VERSIONS":
            passed = equal and link is not None
        elif expected == "SEPARATE":
            passed = not equal and link is None
        elif expected == "ABSTAIN_DEFINITIVE_MERGE":
            passed = (not equal and link is None
                      and left[0].identity_status == right[0].identity_status == "UNKNOWN_OCCURRENCE")
    if link:
        for row in (left[0], right[0]):
            if row.fact.fact_id not in link.evidence_by_fact:
                passed = False
            if row.fact.record_id not in link.source_record_ids:
                passed = False
        passed = passed and len({f.fact.fact_id for f in (*left, *right)}) == 2
    return {"group_id":group["group_id"],"expected":expected,"status":"PASS" if passed else "FAIL",
            "link":asdict(link) if link else None,
            "retained_fact_versions":[asdict(row) for row in (*left, *right)]}


def run(name):
    if not name or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in name):
        raise ValueError("invalid_name")
    dest = BASE / name
    if dest.exists():
        raise ValueError("artifact_exists_choose_fresh_name")
    bookpath = BASE / "d068-workforce-casebook-v2/casebook.json"
    manifestpath = bookpath.with_name("freeze-manifest.json")
    if sha(bookpath) != CASEBOOK_SHA or sha(manifestpath) != MANIFEST_SHA:
        raise ValueError("frozen_casebook_changed")
    book = json.loads(bookpath.read_text(encoding="utf-8"))
    results = []; rows = {}
    for case in book["cases"]:
        result, actual = evaluate_case(case)
        results.append(result);rows[case["case_id"]] = actual
    identities = [evaluate_identity(group, rows) for group in book["identity_groups"]]
    feedpath = ARTIFACTS / "raw-news-v4/approved-field-v1/development/feed.jsonl"
    if sha(feedpath) != FEED_SHA:
        raise ValueError("frozen_feed_changed")
    records = [raw for line in feedpath.read_text(encoding="utf-8").splitlines() for raw in json.loads(line)["records"]]
    facts = [row for raw in records for row in scope.extract_workforce_direct(
        raw["title"], record_id=raw["record_id"], observed_at_utc=raw["observed_at_utc"])]
    witness_ids = {case["raw"]["record_id"] for case in book["cases"] if case["raw"]["source"] != "synthetic-workforce.example" and case["permitted_facts"]}
    unreviewed = sorted({row.fact.record_id for row in facts} - witness_ids)
    allowed = scope._policy_supported(scope._load_policy())
    qualified_results = []; qualified_rows = {}; qualified_facts = []
    if allowed:
        for case in book["cases"]:
            result, actual = evaluate_case(case, scope.extract_qualified_workforce)
            qualified_results.append(result); qualified_rows[case["case_id"]] = actual
        qualified_facts = [row for raw in records for row in scope.extract_qualified_workforce(
            raw["title"], record_id=raw["record_id"], observed_at_utc=raw["observed_at_utc"])]
    qualified_identities = ([evaluate_identity(group, qualified_rows) for group in book["identity_groups"]]
                            if allowed else [])
    source_names = ["src/labflybain/atomic_facts_v4.py","src/labflybain/workforce_scope_v4.py",
                    "src/labflybain/workforce_scope_policy_v4.json",
                    "experiments/LAB-001-market-loom/atomic_casebook_probe_v4.py",
                    "experiments/LAB-001-market-loom/workforce_scope_probe_v4.py"]
    summary = {"casebook_version":book["casebook_version"],"casebook_sha256":CASEBOOK_SHA,
               "manifest_sha256":MANIFEST_SHA,"source_sha256":{n:sha(ROOT/n) for n in source_names},
               "closed_case_verdicts":dict(Counter(r["closed_output_check"] for r in results)),
               "failure_categories":dict(Counter(f["category"] for r in results for f in r["failures"])),
               "identity_verdicts":dict(Counter(r["status"] for r in identities)),
               "real_frozen_records":len(book["real_record_ids"]),"real_positive_records":len(witness_ids),
               "raw_diagnostic_records":len(records),"diagnostic_scope_facts":len(facts),
               "diagnostic_scope_raw_records":len({r.fact.record_id for r in facts}),
               "unreviewed_emission_record_ids":unreviewed,
               "qualified_api_allowed":allowed,
               "qualified_api_closed_case_verdicts":dict(Counter(r["closed_output_check"] for r in qualified_results)) if allowed else None,
               "qualified_api_identity_verdicts":dict(Counter(r["status"] for r in qualified_identities)) if allowed else None,
               "qualified_api_raw_matches_diagnostic":[asdict(row) for row in qualified_facts] == [asdict(row) for row in facts] if allowed else None,
               "scope_qualification":"PENDING_REVIEW_ALLOWLIST_AND_FREEZE",
               "global_atomic_stage":"SHADOW_ONLY","candidate_integration":False,
               "contestant_replay":False,"matrix_regression":False,"usable_angles":None,
               "runtime_boundary":"raw_title_record_id_observed_time_only; evaluation IDs/labels never extractor inputs",
               "limits":"Frozen known development + synthetic controls; not human gold/unseen/population precision. No global identity changes."}
    dest.mkdir(exist_ok=False)
    for n,v in [("case-results.json",results),("identity-results.json",identities),
                ("diagnostic-fact-index.json",[asdict(f) for f in facts]),
                ("qualified-case-results.json",qualified_results),("qualified-identity-results.json",qualified_identities),
                ("qualified-fact-index.json",[asdict(f) for f in qualified_facts]),("summary.json",summary)]:
        save(dest/n,v)
    for name in source_names:
        target = dest / "source-snapshot" / name
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as output:
            output.write((ROOT/name).read_bytes())
    return summary


if __name__ == "__main__":
    reads = set(); blocked = []
    def audit(event,args):
        if event != "open" or not isinstance(args[0],(str,bytes)):
            return
        mode,flags = args[1],args[2]
        reading = ((isinstance(mode,str) and ("r" in mode or "+" in mode))
                   or (mode is None and flags & (os.O_RDONLY|os.O_WRONLY|os.O_RDWR) != os.O_WRONLY))
        if reading:
            path = str(Path(os.fsdecode(args[0])).resolve())
            if "news-matrix-" in path.casefold() or Path(path).name.casefold() == "runtime-prior.json":
                blocked.append(path);raise RuntimeError("matrix_workforce_read_forbidden")
            reads.add(path)
    sys.addaudithook(audit)
    parser = argparse.ArgumentParser(description=__doc__);parser.add_argument("--name",required=True)
    args = parser.parse_args();summary = run(args.name)
    save(BASE/args.name/"runtime-read-audit.json",{"read_paths":sorted(reads),"matrix_read_attempts":blocked,
                                                "no_matrix_reads_observed":not blocked,
                                                "scope":"CPython open after startup imports; excludes OS/native/programmatic reads"})
    print(json.dumps(summary,indent=2))
