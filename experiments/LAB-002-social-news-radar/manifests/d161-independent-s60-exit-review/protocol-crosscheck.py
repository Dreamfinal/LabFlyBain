from pathlib import Path
import hashlib, json, subprocess

ROOT = Path(__file__).resolve().parents[4]
PLAN = json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d159-s60-dev-readiness-plan/run-plan.json").read_bytes())
RESULT = json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness/shared-dev-readiness.json").read_bytes())

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

errors=[]
if PLAN.get("phase")!="S60 / BENCHMARK_READY": errors.append("PLAN_PHASE")
if PLAN.get("purpose")!="DEV_SHARED_HARNESS_READINESS": errors.append("PLAN_PURPOSE")
if PLAN.get("policies")!=["Code-9","Fly-1"]: errors.append("PLAN_POLICIES")
if PLAN.get("episodes")!=448 or PLAN.get("fresh_child_runs")!=896: errors.append("PLAN_COUNTS")
if PLAN.get("one_pass_only") is not True or PLAN.get("manual_rerun_prohibited") is not True: errors.append("PLAN_ONE_PASS")
if PLAN.get("hybrid_retained") is not False: errors.append("PLAN_HYBRID")
if PLAN.get("locked_data_authorized") is not False or PLAN.get("s70_authorized") is not False: errors.append("PLAN_LOCKED_BOUNDARY")
if PLAN.get("frozen_pair")!={"condition":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"}: errors.append("PLAN_PAIR")

mc=PLAN.get("measurement_contract",{})
if mc.get("child_cpu_hard_ceiling_seconds")!=0.1: errors.append("CPU_CEILING")
if mc.get("child_peak_rss_hard_ceiling_bytes")!=67108864: errors.append("RSS_CEILING")
if mc.get("cpu_qualification")!="at least 20 positive clock steps and positive-step GCD <1ms": errors.append("CPU_QUALIFICATION_RULE")
if mc.get("cpu_unqualified_disposition")!="No comparative CPU claim; not itself a hard-ceiling failure.": errors.append("CPU_UNQUALIFIED_RULE")

if RESULT.get("hybrid_retained") is not False or RESULT.get("locked_data_generated_or_inspected") is not False: errors.append("RESULT_BOUNDARY")
if RESULT.get("summary",{}).get("cpu_comparison_qualified") is not False: errors.append("RESULT_CPU_QUALIFICATION")
if RESULT.get("summary",{}).get("cpu_comparison_note")!="UNQUALIFIED: frozen Protocol V1 forbids comparative CPU claims": errors.append("RESULT_CPU_NOTE")

for key in ("code_result","fly_result"):
    item=PLAN["frozen_results"][key]
    payload=(ROOT/item["path"]).read_bytes()
    if len(payload)!=item["bytes"] or sha(payload)!=item["sha256"]:
        errors.append("FROZEN_RESULT_PIN_"+key)

scope=subprocess.check_output(
    ["git","diff","--name-only","a6a9229..f9f7ead","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope: errors.append("D159_D160_SCIENTIFIC_DIFF")

code_scope=subprocess.check_output(
    ["git","diff","--name-only","ec68910..f9f7ead","--",
     "src/lab002_code_s40.py","scripts/lab002_s40.py",
     "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"],
    cwd=ROOT,text=True
).strip()
if code_scope: errors.append("CODE_IMMUTABILITY")

fly_scope=subprocess.check_output(
    ["git","diff","--name-only","2581ae2..f9f7ead","--",
     "src/lab002_fly_s50.py","scripts/lab002_s50.py",
     "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json"],
    cwd=ROOT,text=True
).strip()
if fly_scope: errors.append("FLY_IMMUTABILITY")

processed = ROOT/"data/processed"
locked_paths=[str(p.relative_to(ROOT)) for p in processed.iterdir() if "lab002" in p.name.lower() and "locked" in p.name.lower()]
if locked_paths: errors.append("LOCKED_DATA_PRESENT")

print(json.dumps({
    "schema_version":1,
    "decision_id":"D-161",
    "plan_phase":PLAN.get("phase"),
    "purpose":PLAN.get("purpose"),
    "policies":PLAN.get("policies"),
    "episodes":PLAN.get("episodes"),
    "fresh_child_runs":PLAN.get("fresh_child_runs"),
    "frozen_pair":PLAN.get("frozen_pair"),
    "cpu_qualification_rule":mc.get("cpu_qualification"),
    "cpu_unqualified_disposition":mc.get("cpu_unqualified_disposition"),
    "result_cpu_comparison_qualified":RESULT.get("summary",{}).get("cpu_comparison_qualified"),
    "d159_to_d160_src_scripts_tests_data_diff":scope,
    "frozen_code_source_result_diff_since_d150":code_scope,
    "frozen_fly_source_result_diff_since_d155":fly_scope,
    "lab002_locked_paths_present":locked_paths,
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
},indent=2,sort_keys=True))
