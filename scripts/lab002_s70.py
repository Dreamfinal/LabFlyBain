"""LAB-002 S70 commitment, locked generation, execution and sealing CLI."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lab002_s70_locked import (  # noqa: E402
    BATCH_IDS,
    S70Invalid,
    generate_locked_material,
    load_secret_file,
    public_generation_seal,
    run_locked_batch,
    seed_commitment,
    sha,
    write_locked_material,
)


def json_bytes(obj: object) -> bytes:
    return (
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(
        b"blob " + str(len(data)).encode("ascii") + b"\0" + data
    ).hexdigest()


def git(*args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=ROOT, input=input_bytes, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout


def verify_plan(plan: dict) -> None:
    if plan.get("schema_version") != 1 or plan.get("phase") != "S70 / RUNNING":
        raise RuntimeError("RUN_PLAN_SCHEMA")
    if plan.get("purpose") != "LOCKED_A_B_ONE_PASS":
        raise RuntimeError("RUN_PLAN_PURPOSE")
    if plan.get("batch_ids") != list(BATCH_IDS):
        raise RuntimeError("RUN_PLAN_BATCH_IDS")
    if plan.get("condition") != {
        "name":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"
    }:
        raise RuntimeError("RUN_PLAN_CONDITION")
    if plan.get("locked_batches_generated") is not False:
        raise RuntimeError("RUN_PLAN_ALREADY_GENERATED")
    impl = plan.get("implementation_commit")
    if not isinstance(impl,str) or len(impl)<7:
        raise RuntimeError("RUN_PLAN_IMPLEMENTATION_COMMIT")
    if subprocess.run(
        ["git","merge-base","--is-ancestor",impl,"HEAD"],cwd=ROOT,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE
    ).returncode != 0:
        raise RuntimeError("RUN_PLAN_IMPLEMENTATION_NOT_ANCESTOR")
    tracked = git("status","--porcelain","--untracked-files=no").decode("utf-8")
    if tracked.strip():
        raise RuntimeError("TRACKED_WORKTREE_NOT_CLEAN")
    for item in plan.get("implementation_files",[]):
        path=item["path"]
        blob=git("cat-file","blob",f"HEAD:{path}")
        if (
            len(blob)!=item["bytes"]
            or sha(blob)!=item["sha256"]
            or blob_sha1(blob)!=item["git_blob_sha1"]
        ):
            raise RuntimeError("IMPLEMENTATION_PIN_MISMATCH:"+path)
        work=(ROOT/path).read_bytes()
        clean=git(
            "hash-object",f"--path={path}","--stdin",input_bytes=work
        ).decode("ascii").strip()
        if clean!=item["git_blob_sha1"]:
            raise RuntimeError("IMPLEMENTATION_WORKTREE_MISMATCH:"+path)
    for item in plan.get("frozen_files",[]):
        payload=(ROOT/item["path"]).read_bytes()
        if len(payload)!=item["bytes"] or sha(payload)!=item["sha256"]:
            raise RuntimeError("FROZEN_FILE_PIN_MISMATCH:"+item["path"])
    if platform.python_implementation()!=plan["runtime"]["implementation"]:
        raise RuntimeError("RUNTIME_IMPLEMENTATION")
    if platform.python_version()!=plan["runtime"]["version"]:
        raise RuntimeError("RUNTIME_VERSION")
    commitments=plan.get("seed_commitments",{})
    if set(commitments)!=set(BATCH_IDS):
        raise RuntimeError("COMMITMENT_BATCH_SET")
    if any(
        not isinstance(value,str)
        or len(value)!=64
        or any(c not in "0123456789abcdef" for c in value)
        for value in commitments.values()
    ):
        raise RuntimeError("COMMITMENT_FORMAT")
def provenance_from_plan(plan: dict) -> dict:
    return {
        "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
        "s70_implementation_commit":plan["implementation_commit"],
        "commitment_plan_commit":git("rev-parse","HEAD").decode("ascii").strip(),
        "runtime":plan["runtime"],
        "frozen_code_result_sha256":plan["frozen_results"]["code_result_sha256"],
        "frozen_fly_result_sha256":plan["frozen_results"]["fly_result_sha256"],
        "frozen_s60_result_sha256":plan["frozen_results"]["s60_result_sha256"],
    }


def generate_one(plan: dict, batch_id: str, secret_file: Path, out: Path) -> dict:
    verify_plan(plan)
    if batch_id not in BATCH_IDS:
        raise RuntimeError("BATCH_ID")
    if out.exists():
        raise RuntimeError("LOCKED_OUTPUT_ALREADY_EXISTS")
    secret=load_secret_file(secret_file)
    if secret.batch_id!=batch_id:
        raise RuntimeError("SECRET_BATCH_ID")
    commitment=seed_commitment(secret)
    if commitment!=plan["seed_commitments"][batch_id]:
        raise RuntimeError("SECRET_COMMITMENT_MISMATCH")
    material=generate_locked_material(
        secret,provenance=provenance_from_plan(plan)
    )
    summary=write_locked_material(material,out)
    return public_generation_seal(batch_id,commitment,summary)


def _resource_public_summary(result: dict) -> dict:
    code_cpu=[]; fly_cpu=[]; code_rss=[]; fly_rss=[]
    code_cpuq=fly_cpuq=0
    for row in result["runs"]:
        cr=row["code"]["resource"]; fr=row["fly"]["resource"]
        code_cpu.append(cr["process_cpu_seconds"])
        fly_cpu.append(fr["process_cpu_seconds"])
        code_rss.append(cr["peak_rss_bytes"])
        fly_rss.append(fr["peak_rss_bytes"])
        code_cpuq += int(bool(cr["cpu_qualified"]))
        fly_cpuq += int(bool(fr["cpu_qualified"]))
    return {
        "max_code_child_cpu_seconds":max(code_cpu),
        "max_fly_child_cpu_seconds":max(fly_cpu),
        "max_code_peak_rss_bytes":max(code_rss),
        "max_fly_peak_rss_bytes":max(fly_rss),
        "code_cpu_qualified_episodes":code_cpuq,
        "fly_cpu_qualified_episodes":fly_cpuq,
        "cpu_comparison_qualified":(
            code_cpuq==result["episodes"] and fly_cpuq==result["episodes"]
        ),
    }


def run_one(plan: dict, batch_id: str, batch_root: Path, out: Path) -> dict:
    verify_plan(plan)
    if batch_id not in BATCH_IDS:
        raise RuntimeError("BATCH_ID")
    if out.exists():
        raise RuntimeError("LOCKED_RUN_OUTPUT_ALREADY_EXISTS")
    result=run_locked_batch(batch_root,batch_id)
    temp=out.with_suffix(out.suffix+".tmp")
    temp.parent.mkdir(parents=True,exist_ok=True)
    temp.write_bytes(json_bytes(result))
    os.replace(temp,out)
    raw=out.read_bytes()
    return {
        "schema_version":1,
        "batch_id":batch_id,
        "run_output_bytes":len(raw),
        "run_output_sha256":sha(raw),
        "episodes":448,
        "fresh_child_runs":896,
        "condition":"A",
        "code_index":9,
        "fly_index":1,
        "condition_B":"NOT_MATCHED",
        "resource_gates":_resource_public_summary(result),
    }


def build_analysis_input_seal(
    plan: dict,
    generation_seals: list[dict],
    run_seals: list[dict],
) -> dict:
    verify_plan(plan)
    gen={x["batch_id"]:x for x in generation_seals}
    run={x["batch_id"]:x for x in run_seals}
    if set(gen)!=set(BATCH_IDS) or set(run)!=set(BATCH_IDS):
        raise RuntimeError("ANALYSIS_SEAL_BATCH_SET")
    manifest={
        "schema_version":1,
        "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1",
        "phase":"S70 / RUNNING",
        "condition":"A",
        "code_index":9,
        "fly_index":1,
        "condition_B":"NOT_MATCHED",
        "batches":[{
            "batch_id":bid,
            "seed_commitment":gen[bid]["seed_commitment"],
            "visible_sha256":gen[bid]["visible_sha256"],
            "truth_sha256":gen[bid]["truth_sha256"],
            "run_output_sha256":run[bid]["run_output_sha256"],
        } for bid in BATCH_IDS],
        "analysis_contract":"Protocol V1 section 5; no analysis performed in S70",
    }
    payload=json_bytes(manifest)
    return {
        "manifest":manifest,
        "analysis_input_manifest_bytes":len(payload),
        "analysis_input_manifest_sha256":sha(payload),
    }
def main() -> int:
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest="cmd",required=True)

    gen=sub.add_parser("generate")
    gen.add_argument("--plan",required=True,type=Path)
    gen.add_argument("--batch-id",required=True)
    gen.add_argument("--secret-file",required=True,type=Path)
    gen.add_argument("--output",required=True,type=Path)
    gen.add_argument("--seal-output",required=True,type=Path)

    run=sub.add_parser("run")
    run.add_argument("--plan",required=True,type=Path)
    run.add_argument("--batch-id",required=True)
    run.add_argument("--batch-root",required=True,type=Path)
    run.add_argument("--output",required=True,type=Path)
    run.add_argument("--seal-output",required=True,type=Path)

    seal=sub.add_parser("analysis-seal")
    seal.add_argument("--plan",required=True,type=Path)
    seal.add_argument("--generation-seal",action="append",required=True,type=Path)
    seal.add_argument("--run-seal",action="append",required=True,type=Path)
    seal.add_argument("--output",required=True,type=Path)

    args=parser.parse_args()
    plan=json.loads(args.plan.read_bytes())
    if args.cmd=="generate":
        result=generate_one(
            plan,args.batch_id,args.secret_file,args.output
        )
        args.seal_output.parent.mkdir(parents=True,exist_ok=True)
        args.seal_output.write_bytes(json_bytes(result))
        print(json.dumps({
            "batch_id":result["batch_id"],
            "visible_sha256":result["visible_sha256"],
            "truth_sha256":result["truth_sha256"],
            "episodes":result["episodes"],
            "rows":result["rows"],
        },indent=2,sort_keys=True))
        return 0
    if args.cmd=="run":
        result=run_one(
            plan,args.batch_id,args.batch_root,args.output
        )
        args.seal_output.parent.mkdir(parents=True,exist_ok=True)
        args.seal_output.write_bytes(json_bytes(result))
        print(json.dumps({
            "batch_id":result["batch_id"],
            "run_output_sha256":result["run_output_sha256"],
            "episodes":result["episodes"],
            "fresh_child_runs":result["fresh_child_runs"],
            "resource_gates":result["resource_gates"],
        },indent=2,sort_keys=True))
        return 0
    result=build_analysis_input_seal(
        plan,
        [json.loads(p.read_bytes()) for p in args.generation_seal],
        [json.loads(p.read_bytes()) for p in args.run_seal],
    )
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(json_bytes(result))
    print(json.dumps({
        "analysis_input_manifest_sha256":result["analysis_input_manifest_sha256"],
        "batches":[x["batch_id"] for x in result["manifest"]["batches"]],
    },indent=2,sort_keys=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
