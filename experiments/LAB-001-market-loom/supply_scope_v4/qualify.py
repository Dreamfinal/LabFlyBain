"""Closed Supply qualification against a pre-source immutable casebook."""
import argparse
from collections import Counter
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import re
import sys

READS=set();BLOCKED=[]
def audit(event,args):
    if event!="open" or not isinstance(args[0],(str,bytes)): return
    mode,flags=args[1:3]
    reading=(isinstance(mode,str) and ("r" in mode or "+" in mode)) or (mode is None and flags & (os.O_WRONLY|os.O_RDWR)!=os.O_WRONLY)
    if reading:
        path=str(Path(os.fsdecode(args[0])).resolve())
        if "news-matrix-" in path.casefold() or Path(path).name.casefold()=="runtime-prior.json":
            BLOCKED.append(path);raise RuntimeError("matrix_supply_read_forbidden")
        READS.add(path)
if __name__=="__main__": sys.addaudithook(audit)
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"src"))
from labflybain import supply_scope_v4 as scope
from labflybain.supply_scope_v4.bundle_check import verify_bundle
ARTIFACTS=Path("C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts")
BASE=ARTIFACTS/"atomic-shadow-v4"
BOOK_SHA="cf65766fa39c7839033a66b29298fe35fc2d69ba975f8af9ecf93ac752f6f199"
MANIFEST_SHA="03305eb513b6b07e7d69cc26a7875fef1554c4741659f5f4fd4c2c1559351fc4"
FEED_SHA="9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7"
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path): return json.loads(path.read_text(encoding="utf-8"))
def save(path,value):
    with path.open("x",encoding="utf-8",newline="\n") as f:json.dump(value,f,indent=2,ensure_ascii=False);f.write("\n")
def protected():
    result={}
    for name,value,refs in [("d068-workforce-qualified-bundle1","e3ff4ab15f73c3d8bf773ac8cb691eaf98f9cfb91bb9d54fcfc422f87d4a9f3c",ARTIFACTS),
                            ("d069-product-qualified-bundle1","9f3a476784120befe04aa6205223559548c271ae2014816306566ed45cd0af20",BASE)]:
        b=verify_bundle(ROOT,refs,BASE/name/"freeze-manifest.json",value)
        result[name]={"manifest_sha256":value,"source_config_sha256":b["source_config_sha256"]}
    return result
def view(row):
    f=row.fact
    keys=["fact_class","subject","predicate","object_text","metric","direction","instrument","market_session","period",
          "temporal_phase","quantities","quantity_evidence","catalyst_spans","context_annotations","scope_text","context_kind",
          "comparison_status","assertion_status","evidence_span","span_start","span_end"]
    data=asdict(f);result={k:data[k] for k in keys}
    for k in ["quantities","quantity_evidence","catalyst_spans","context_annotations"]:result[k]=list(result[k])
    result["bindings"]={k:asdict(v) for k,v in f.bindings.items()}
    result.update({k:getattr(row,k) for k in ["scope_id","extractor_version","production_owner","product","category",
                                            "constraint_kind","direction_rule","identity_status","identity_attributes"]})
    return result
def evaluate_case(case,extractor=None):
    raw=case["raw"];expected=case["permitted_facts"];extractor=extractor or scope.extract_supply_direct
    rows=extractor(raw["title"],record_id=raw["record_id"],observed_at_utc=raw["observed_at_utc"])
    failures=[]
    if len(rows)!=len(expected):failures.append({"category":"EXTRA_FACT" if len(rows)>len(expected) else "MISSING_PERMITTED_FACT"})
    for row,e in zip(rows,expected):
        actual=view(row)
        for key in set(actual)|set(e):
            if actual.get(key)!=e.get(key):failures.append({"category":"CLOSED_FIELD_MISMATCH","field":key})
        f=row.fact
        for key,s in f.bindings.items():
            if not 0<=s.start<s.end<=f.span_end or raw["title"][s.start:s.end]!=s.text:
                failures.append({"category":"NONLITERAL_BINDING","field":key})
        if f.record_id!=raw["record_id"] or row.source_title!=raw["title"] or row.observed_at_utc!=raw["observed_at_utc"]:
            failures.append({"category":"RAW_PROVENANCE"})
        identity=scope._hash([scope.SCOPE_ID,e["identity_attributes"]]) if e["identity_status"]=="SUPPORTED_EVENT_SIGNATURE" else scope._hash([scope.SCOPE_ID,f.fact_id,"UNKNOWN_EPISODE"])
        if f.event_identity!=identity or f.identity_basis!=e["identity_status"]:failures.append({"category":"IDENTITY_MISMATCH"})
    return {"case_id":case["case_id"],"status":"FAIL" if failures else "PASS","failures":failures},rows
def evaluate_identity(group,rows):
    pairs=[rows[c] for c in group["case_ids"]];expected=group["expected"];link=None
    if all(len(p)==1 for p in pairs):
        left,right=[p[0] for p in pairs];link=scope.supply_event_link(left,right)
        same=left.fact.event_identity==right.fact.event_identity
        if expected=="MERGE_VERSIONS":
            ok=bool(same and link and link.literal_evidence==(left.fact.bindings,right.fact.bindings) and
                    link.source_record_ids==(left.fact.record_id,right.fact.record_id) and
                    link.source_fact_ids==(left.fact.fact_id,right.fact.fact_id) and
                    link.discriminating_attributes==left.identity_attributes==right.identity_attributes)
        else:ok=expected in ["SEPARATE","ABSTAIN_DEFINITIVE_MERGE"] and not same and link is None
    else:ok=expected=="REJECT_MISSING_ACTION" and any(not p for p in pairs) and any(p for p in pairs)
    return {"group_id":group["group_id"],"status":"PASS" if ok else "FAIL","expected":expected,"link":asdict(link) if link else None}
def run(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,100}",name):raise ValueError("unsafe_name")
    dest=BASE/name
    if dest.exists():raise FileExistsError("artifact_exists")
    before=protected()
    bookpath=BASE/"d070-supply-casebook-v1/casebook.json";manifestpath=bookpath.with_name("freeze-manifest.json")
    if sha(bookpath)!=BOOK_SHA or sha(manifestpath)!=MANIFEST_SHA:raise ValueError("frozen_casebook_drift")
    book=load(bookpath);results=[];rows={}
    for case in book["cases"]:
        result,actual=evaluate_case(case);results.append(result);rows[case["case_id"]]=actual
    identities=[evaluate_identity(g,rows) for g in book["identity_groups"]]
    feed=ARTIFACTS/"raw-news-v4/approved-field-v1/development/feed.jsonl"
    if sha(feed)!=FEED_SHA:raise ValueError("frozen_feed_drift")
    records=[r for line in feed.read_text(encoding="utf-8").splitlines() for r in json.loads(line)["records"]]
    facts=[row for r in records for row in scope.extract_supply_direct(r["title"],record_id=r["record_id"],observed_at_utc=r["observed_at_utc"])]
    allowed=scope._policy_supported(scope._load_policy());qr=[];qrows={}
    if allowed:
        for case in book["cases"]:
            result,actual=evaluate_case(case,scope.extract_qualified_supply);qr.append(result);qrows[case["case_id"]]=actual
    qi=[evaluate_identity(g,qrows) for g in book["identity_groups"]] if allowed else []
    qfacts=[row for r in records for row in scope.extract_qualified_supply(r["title"],record_id=r["record_id"],observed_at_utc=r["observed_at_utc"])] if allowed else []
    witnesses={c["raw"]["record_id"] for c in book["cases"] if c["family"]=="real-frozen-witness" and c["permitted_facts"]}
    summary={"closed_case_verdicts":dict(Counter(r["status"] for r in results)),"identity_verdicts":dict(Counter(r["status"] for r in identities)),
             "qualified_api_allowed":allowed,"qualified_case_verdicts":dict(Counter(r["status"] for r in qr)),
             "qualified_identity_verdicts":dict(Counter(r["status"] for r in qi)),"qualified_raw_matches_diagnostic":qfacts==facts if allowed else None,
             "real_frozen_records":len(book["real_record_ids"]),"real_positive_records":len(witnesses),"raw_diagnostic_records":len(records),
             "fact_versions":len(facts),"unreviewed_emission_record_ids":sorted({r.fact.record_id for r in facts}-witnesses),
             "old_bundles_verified":protected()==before,"scope_id":scope.SCOPE_ID,"qualification":"PENDING_REVIEW_AND_BUNDLE",
             "semantic_consumer_enabled":False,"candidate_integration":False,"contestant_replay":False,"usable_angles":None}
    dest.mkdir(exist_ok=False)
    for filename,data in [("case-results.json",results),("identity-results.json",identities),("qualified-case-results.json",qr),
                          ("qualified-identity-results.json",qi),("diagnostic-fact-index.json",[asdict(f) for f in facts]),
                          ("qualified-fact-index.json",[asdict(f) for f in qfacts]),("summary.json",summary),("protected-bundles.json",before)]:
        save(dest/filename,data)
    names=[scope.SELF_PATH,scope.FOUNDATION_PATH,"src/labflybain/supply_scope_v4/policy.json",
           "src/labflybain/supply_scope_v4/bundle_check.py","experiments/LAB-001-market-loom/supply_scope_v4/qualify.py"]
    for name in names:
        target=dest/"source-snapshot"/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write((ROOT/name).read_bytes())
    save(dest/"source-sha256.json",{n:sha(ROOT/n) for n in names})
    return summary
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--name",required=True);args=parser.parse_args()
    result=run(args.name)
    save(BASE/args.name/"runtime-read-audit.json",{"read_paths":sorted(READS),"matrix_read_attempts":BLOCKED,
         "no_matrix_reads_observed":not BLOCKED,"limits":"CPython open before project imports; not OS/native hermetic trace."})
    print(json.dumps(result,indent=2))
