"""LAB-002 Protocol V2 recovery locked generation/execution CLI."""
from __future__ import annotations

import argparse, hashlib, json, os, platform, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"src"
if str(SRC) not in sys.path:
    sys.path.insert(0,str(SRC))

from lab002_s70_v2 import (
    BATCH_IDS, PROTOCOL_ID, RSS_LIMIT_BYTES, V2_CPU_LIMIT_SECONDS,
    generate_locked_material, load_secret_file, run_locked_batch,
    seed_commitment, sha, v2_public_generation_seal, write_locked_material,
)


def json_bytes(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode("utf-8")


def git(*args,input_bytes=None):
    return subprocess.run(["git",*args],cwd=ROOT,input=input_bytes,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout


def blob_sha1(data:bytes)->str:
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()


def verify_plan(plan:dict)->None:
    if plan.get("schema_version")!=1 or plan.get("phase")!="S70 / RUNNING":
        raise RuntimeError("V2_PLAN_SCHEMA")
    if plan.get("protocol_id")!=PROTOCOL_ID or plan.get("purpose")!="V2_LOCKED_A_B_ONE_PASS":
        raise RuntimeError("V2_PLAN_PURPOSE")
    if plan.get("batch_ids")!=list(BATCH_IDS):
        raise RuntimeError("V2_PLAN_BATCH_IDS")
    if plan.get("condition")!={"name":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"}:
        raise RuntimeError("V2_PLAN_CONDITION")
    exe=plan.get("execution",{})
    if exe.get("one_pass_only") is not True or exe.get("manual_rerun_prohibited") is not True:
        raise RuntimeError("V2_PLAN_ONE_PASS")
    if exe.get("child_cpu_hard_ceiling_seconds")!=V2_CPU_LIMIT_SECONDS:
        raise RuntimeError("V2_PLAN_CPU_LIMIT")
    if exe.get("child_peak_rss_hard_ceiling_bytes")!=RSS_LIMIT_BYTES:
        raise RuntimeError("V2_PLAN_RSS_LIMIT")
    if plan.get("locked_batches_generated") is not False or plan.get("locked_execution_started") is not False:
        raise RuntimeError("V2_PLAN_PREFLIGHT_BOUNDARY")
    impl=plan.get("implementation_commit")
    if not isinstance(impl,str) or subprocess.run(["git","merge-base","--is-ancestor",impl,"HEAD"],cwd=ROOT).returncode!=0:
        raise RuntimeError("V2_IMPLEMENTATION_COMMIT")
    if git("status","--porcelain","--untracked-files=no").decode().strip():
        raise RuntimeError("TRACKED_WORKTREE_NOT_CLEAN")
    for item in plan.get("implementation_files",[]):
        blob=git("cat-file","blob",f"HEAD:{item['path']}")
        blob_id=git("rev-parse",f"HEAD:{item['path']}").decode().strip()
        if len(blob)!=item["bytes"] or sha(blob)!=item["sha256"] or blob_id!=item["git_blob_sha1"]:
            raise RuntimeError("V2_IMPLEMENTATION_PIN:"+item["path"])
    for item in plan.get("frozen_files",[]):
        commit=item["pin_commit"]
        blob=git("cat-file","blob",f"{commit}:{item['path']}")
        blob_id=git("rev-parse",f"{commit}:{item['path']}").decode().strip()
        if len(blob)!=item["bytes"] or sha(blob)!=item["sha256"] or blob_id!=item["git_blob_sha1"]:
            raise RuntimeError("V2_FROZEN_PIN:"+item["path"])
    if platform.python_implementation()!=plan["runtime"]["implementation"] or platform.python_version()!=plan["runtime"]["version"]:
        raise RuntimeError("V2_RUNTIME")
    commits=plan.get("seed_commitments",{})
    if set(commits)!=set(BATCH_IDS) or any(len(v)!=64 or any(c not in "0123456789abcdef" for c in v) for v in commits.values()):
        raise RuntimeError("V2_COMMITMENTS")
def provenance(plan):
    return {
        "protocol_id":PROTOCOL_ID,
        "v2_implementation_commit":plan["implementation_commit"],
        "commitment_plan_commit":git("rev-parse","HEAD").decode().strip(),
        "runtime":plan["runtime"],
        "historical_v1_failure_preserved":True,
    }


def generate_one(plan,batch_id,secret_file,out):
    verify_plan(plan)
    if batch_id not in BATCH_IDS or out.exists():
        raise RuntimeError("V2_GENERATE_PREFLIGHT")
    secret=load_secret_file(secret_file)
    if secret.batch_id!=batch_id or seed_commitment(secret)!=plan["seed_commitments"][batch_id]:
        raise RuntimeError("V2_SECRET_COMMITMENT")
    material=generate_locked_material(secret,provenance=provenance(plan))
    summary=write_locked_material(material,out)
    return v2_public_generation_seal(batch_id,seed_commitment(secret),summary)


def resource_summary(result):
    cc=[]; fc=[]; cr=[]; fr=[]; cq=fq=0
    for row in result["runs"]:
        c=row["code"]["resource"]; f=row["fly"]["resource"]
        cc.append(c["process_cpu_seconds"]); fc.append(f["process_cpu_seconds"])
        cr.append(c["peak_rss_bytes"]); fr.append(f["peak_rss_bytes"])
        cq+=int(bool(c["cpu_qualified"])); fq+=int(bool(f["cpu_qualified"]))
    return {
        "max_code_child_cpu_seconds":max(cc),"max_fly_child_cpu_seconds":max(fc),
        "max_code_peak_rss_bytes":max(cr),"max_fly_peak_rss_bytes":max(fr),
        "code_cpu_qualified_episodes":cq,"fly_cpu_qualified_episodes":fq,
        "cpu_comparison_qualified":cq==result["episodes"] and fq==result["episodes"],
        "cpu_hard_ceiling_seconds":V2_CPU_LIMIT_SECONDS,
        "rss_hard_ceiling_bytes":RSS_LIMIT_BYTES,
    }


def run_one(plan,batch_id,batch_root,out):
    verify_plan(plan)
    if batch_id not in BATCH_IDS or out.exists():
        raise RuntimeError("V2_RUN_PREFLIGHT")
    result=run_locked_batch(batch_root,batch_id)
    temp=out.with_suffix(out.suffix+".tmp")
    temp.parent.mkdir(parents=True,exist_ok=True)
    temp.write_bytes(json_bytes(result)); os.replace(temp,out)
    raw=out.read_bytes()
    return {
        "schema_version":1,"protocol_id":PROTOCOL_ID,"batch_id":batch_id,
        "run_output_bytes":len(raw),"run_output_sha256":sha(raw),
        "episodes":448,"fresh_child_runs":896,"condition":"A",
        "code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED",
        "resource_gates":resource_summary(result),
    }


def analysis_seal(plan,generation_seals,run_seals):
    verify_plan(plan)
    gen={x["batch_id"]:x for x in generation_seals}; run={x["batch_id"]:x for x in run_seals}
    if set(gen)!=set(BATCH_IDS) or set(run)!=set(BATCH_IDS):
        raise RuntimeError("V2_ANALYSIS_SEAL_BATCH_SET")
    manifest={
        "schema_version":1,"protocol_id":PROTOCOL_ID,"phase":"S70 / RUNNING",
        "condition":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED",
        "batches":[{
            "batch_id":bid,"seed_commitment":gen[bid]["seed_commitment"],
            "visible_sha256":gen[bid]["visible_sha256"],"truth_sha256":gen[bid]["truth_sha256"],
            "run_output_sha256":run[bid]["run_output_sha256"],
        } for bid in BATCH_IDS],
        "analysis_contract":"Protocol V2 inherits V1 section 5 inference; no analysis performed in S70",
    }
    payload=json_bytes(manifest)
    return {"manifest":manifest,"analysis_input_manifest_bytes":len(payload),"analysis_input_manifest_sha256":sha(payload)}
def write_json(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(json_bytes(obj))


def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    g=sub.add_parser("generate")
    g.add_argument("--plan",type=Path,required=True); g.add_argument("--batch-id",required=True)
    g.add_argument("--secret-file",type=Path,required=True); g.add_argument("--output",type=Path,required=True)
    g.add_argument("--seal-output",type=Path,required=True)
    r=sub.add_parser("run")
    r.add_argument("--plan",type=Path,required=True); r.add_argument("--batch-id",required=True)
    r.add_argument("--batch-root",type=Path,required=True); r.add_argument("--output",type=Path,required=True)
    r.add_argument("--seal-output",type=Path,required=True); r.add_argument("--failure-output",type=Path,required=True)
    a=sub.add_parser("analysis-seal")
    a.add_argument("--plan",type=Path,required=True)
    a.add_argument("--generation-seal",type=Path,action="append",required=True)
    a.add_argument("--run-seal",type=Path,action="append",required=True)
    a.add_argument("--output",type=Path,required=True)
    args=p.parse_args(); plan=json.loads(args.plan.read_bytes())
    if args.cmd=="generate":
        result=generate_one(plan,args.batch_id,args.secret_file,args.output)
        write_json(args.seal_output,result)
        print(json.dumps({"batch_id":result["batch_id"],"visible_sha256":result["visible_sha256"],"truth_sha256":result["truth_sha256"]},indent=2))
        return 0
    if args.cmd=="run":
        started=time.time()
        try:
            result=run_one(plan,args.batch_id,args.batch_root,args.output)
        except BaseException as exc:
            failure={
                "schema_version":1,"protocol_id":PROTOCOL_ID,"batch_id":args.batch_id,
                "failure_class":f"{type(exc).__module__}.{type(exc).__name__}",
                "failure_message":str(exc),"accepted_output_exists":args.output.exists(),
                "elapsed_wall_seconds":time.time()-started,
            }
            write_json(args.failure_output,failure)
            raise
        write_json(args.seal_output,result)
        print(json.dumps({"batch_id":result["batch_id"],"run_output_sha256":result["run_output_sha256"],"resource_gates":result["resource_gates"]},indent=2))
        return 0
    result=analysis_seal(plan,[json.loads(x.read_bytes()) for x in args.generation_seal],[json.loads(x.read_bytes()) for x in args.run_seal])
    write_json(args.output,result)
    print(json.dumps({"analysis_input_manifest_sha256":result["analysis_input_manifest_sha256"]},indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
