from pathlib import Path
import hashlib, json, subprocess, sys

ROOT = Path(sys.argv[1]).resolve()
GEN_ROOT = Path(sys.argv[2]).resolve()
RUN_ROOT = Path(sys.argv[3]).resolve()

PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/run-plan.json"
GEN_BASE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation"
RUN_BASE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution"

def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

def jbytes(obj) -> bytes:
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()

plan = json.loads(PLAN.read_bytes())
errors = []
batch_summary = {}

if plan["protocol_id"] != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("PLAN_PROTOCOL")
if plan["condition"] != {"name":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"}:
    errors.append("PLAN_PAIR")
if plan["execution"]["child_cpu_hard_ceiling_seconds"] != 600.0:
    errors.append("PLAN_CPU")
if plan["execution"]["child_peak_rss_hard_ceiling_bytes"] != 67108864:
    errors.append("PLAN_RSS")
if not plan["execution"]["one_pass_only"] or not plan["execution"]["manual_rerun_prohibited"]:
    errors.append("PLAN_ONE_PASS")

for bid, suffix in (("LAB002-V2-LOCKED-A","A"),("LAB002-V2-LOCKED-B","B")):
    gseal = json.loads((GEN_BASE/f"generation-{suffix}-seal.json").read_bytes())
    rseal = json.loads((RUN_BASE/f"run-{suffix}-seal.json").read_bytes())

    cdir = GEN_ROOT/suffix/"contestant"
    obs = (cdir/"observations.jsonl").read_bytes()
    manifest = json.loads((cdir/"manifest.json").read_bytes())
    if sha(obs) != gseal["visible_sha256"] or len(obs) != gseal["visible_bytes"]:
        errors.append(f"VISIBLE_{suffix}")
    if manifest["protocol_id"] != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2" or manifest["split_namespace"] != bid:
        errors.append(f"MANIFEST_{suffix}")

    raw = (RUN_ROOT/f"{suffix}-actions-resources.json").read_bytes()
    if sha(raw) != rseal["run_output_sha256"] or len(raw) != rseal["run_output_bytes"]:
        errors.append(f"RUN_HASH_{suffix}")
    run = json.loads(raw)
    if (
        run["batch_id"] != bid
        or run["protocol_id"] != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2"
        or run["condition"] != "A"
        or run["code_index"] != 9
        or run["fly_index"] != 1
        or run["condition_B"] != "NOT_MATCHED"
        or run["episodes"] != 448
        or run["fresh_child_runs"] != 896
        or run["hybrid_retained"] is not False
    ):
        errors.append(f"RUN_HEADER_{suffix}")
    if run["lane_balance"] != {
        "code_lane_0":224,"code_lane_1":224,"fly_lane_0":224,"fly_lane_1":224
    }:
        errors.append(f"LANE_BALANCE_{suffix}")
    if len(run["runs"]) != 448 or len(manifest["episodes"]) != 448:
        errors.append(f"ROW_COUNT_{suffix}")

    lines = obs.splitlines(keepends=True)
    max_cc=max_fc=max_cr=max_fr=0
    cq=fq=0
    for i, row in enumerate(run["runs"]):
        tape = b"".join(lines[i*256:(i+1)*256])
        th = sha(tape)
        me = manifest["episodes"][i]
        if row["ordinal"] != i or row["tape_sha256"] != th or me["sha256"] != th:
            errors.append(f"TAPE_{suffix}_{i}")
        for policy, lane in (("code",i&1),("fly",1-(i&1))):
            item=row[policy]; res=item["resource"]
            if item["lane"] != lane or res["lane"] != lane:
                errors.append(f"LANE_{suffix}_{i}_{policy}")
            actions=bytes.fromhex(item["actions_hex"])
            if len(actions)!=256 or any(v!=255 and v>15 for v in actions):
                errors.append(f"ACTIONS_{suffix}_{i}_{policy}")
            if sha(actions)!=item["action_sha256"]:
                errors.append(f"ACTION_HASH_{suffix}_{i}_{policy}")
            if res["input_sha256"]!=th or res["consumed_sha256"]!=th:
                errors.append(f"PARITY_{suffix}_{i}_{policy}")
            if res["affinity_mask"]!=1 or res["exit_code"]!=0 or not res["identity"]["is_app_container"]:
                errors.append(f"ISOLATION_{suffix}_{i}_{policy}")
            if res["process_cpu_seconds"]>600.0 or res["peak_rss_bytes"]>67108864:
                errors.append(f"HARD_GATE_{suffix}_{i}_{policy}")
            e2e=row[policy]["end_to_end_cpu_seconds"]
            expected=row["encoder"]["encoder_cpu_seconds"]+res["process_cpu_seconds"]
            if abs(e2e-expected)>1e-12:
                errors.append(f"E2E_CPU_{suffix}_{i}_{policy}")
        cc=row["code"]["resource"]["process_cpu_seconds"]; fc=row["fly"]["resource"]["process_cpu_seconds"]
        cr=row["code"]["resource"]["peak_rss_bytes"]; fr=row["fly"]["resource"]["peak_rss_bytes"]
        max_cc=max(max_cc,cc); max_fc=max(max_fc,fc); max_cr=max(max_cr,cr); max_fr=max(max_fr,fr)
        cq+=int(bool(row["code"]["resource"]["cpu_qualified"]))
        fq+=int(bool(row["fly"]["resource"]["cpu_qualified"]))

    recomputed={
        "max_code_child_cpu_seconds":max_cc,
        "max_fly_child_cpu_seconds":max_fc,
        "max_code_peak_rss_bytes":max_cr,
        "max_fly_peak_rss_bytes":max_fr,
        "code_cpu_qualified_episodes":cq,
        "fly_cpu_qualified_episodes":fq,
        "cpu_comparison_qualified":cq==448 and fq==448,
        "cpu_hard_ceiling_seconds":600.0,
        "rss_hard_ceiling_bytes":67108864,
    }
    if recomputed != rseal["resource_gates"]:
        errors.append(f"RESOURCE_SEAL_{suffix}")
    batch_summary[bid]={
        "run_output_sha256":sha(raw),
        "visible_sha256":sha(obs),
        "max_code_child_cpu_seconds":max_cc,
        "max_fly_child_cpu_seconds":max_fc,
        "max_code_peak_rss_bytes":max_cr,
        "max_fly_peak_rss_bytes":max_fr,
        "code_cpu_qualified_episodes":cq,
        "fly_cpu_qualified_episodes":fq,
    }

analysis=json.loads((RUN_BASE/"analysis-input-seal.json").read_bytes())
expected={
    "schema_version":1,
    "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2",
    "phase":"S70 / RUNNING",
    "condition":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED",
    "batches":[],
    "analysis_contract":"Protocol V2 inherits V1 section 5 inference; no analysis performed in S70",
}
for bid,suffix in (("LAB002-V2-LOCKED-A","A"),("LAB002-V2-LOCKED-B","B")):
    gs=json.loads((GEN_BASE/f"generation-{suffix}-seal.json").read_bytes())
    rs=json.loads((RUN_BASE/f"run-{suffix}-seal.json").read_bytes())
    expected["batches"].append({
        "batch_id":bid,
        "seed_commitment":gs["seed_commitment"],
        "visible_sha256":gs["visible_sha256"],
        "truth_sha256":gs["truth_sha256"],
        "run_output_sha256":rs["run_output_sha256"],
    })
payload=jbytes(expected)
if analysis["manifest"]!=expected or analysis["analysis_input_manifest_sha256"]!=sha(payload) or analysis["analysis_input_manifest_bytes"]!=len(payload):
    errors.append("ANALYSIS_SEAL")

pre=json.loads((RUN_BASE/"run-B-preflight-import-failure.json").read_bytes())
prelog=(RUN_BASE/"run-B-preflight-import-failure.log").read_text(encoding="utf-8",errors="replace")
if (
    pre["scientific_execution_started"] is not False
    or pre["controller_process_started"] is not False
    or "ImportError" not in prelog
):
    errors.append("B_PREFLIGHT")

scope=subprocess.check_output(
    ["git","diff","--name-only","1475cf4..21c21de","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope:
    errors.append("D180_D181_SCIENTIFIC_DIFF")

tracked=subprocess.check_output(["git","ls-files"],cwd=ROOT,text=True).splitlines()
reveal=[p for p in tracked if "reveal" in p.lower() and ("v2" in p.lower() or "locked" in p.lower())]
if reveal:
    errors.append("REVEAL_ALREADY_TRACKED")

status=subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,text=True).strip()
out={
    "schema_version":1,
    "decision_id":"D-182",
    "reviewed_commit":"21c21de",
    "batches":batch_summary,
    "analysis_input_manifest_sha256":analysis["analysis_input_manifest_sha256"],
    "B_precontroller_failure_non_scientific":True,
    "d180_to_d181_src_scripts_tests_data_diff":scope,
    "secret_reveal_artifacts_tracked":reveal,
    "clean_review_worktree":status=="",
    "truth_content_read":False,
    "locked_quality_metrics_computed":False,
    "errors":errors,
    "verdict":"PASS_ACCEPT_D181_SEALED_EXECUTION" if not errors else "FAIL_REVIEW",
}
print(json.dumps(out,indent=2,sort_keys=True))
