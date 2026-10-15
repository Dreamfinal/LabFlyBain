from pathlib import Path
import hashlib, json, re, subprocess

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d159-s60-dev-readiness-plan/run-plan.json"
RESULT = BASE / "shared-dev-readiness.json"
STDOUT = BASE / "run-stdout.json"
STDERR = BASE / "run-stderr.log"
CODE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"
FLY = ROOT / "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

plan = json.loads(PLAN.read_bytes())
raw = RESULT.read_bytes()
x = json.loads(raw)
code_raw = CODE.read_bytes()
fly_raw = FLY.read_bytes()
code = json.loads(code_raw)
fly = json.loads(fly_raw)
errors = []

if x.get("schema_version") != 1 or x.get("phase") != "S60 / BENCHMARK_READY":
    errors.append("RESULT_HEADER")
if x.get("purpose") != "DEV_SHARED_HARNESS_READINESS":
    errors.append("PURPOSE")
if x.get("implementation_commit") != plan["implementation_commit"]:
    errors.append("IMPLEMENTATION_COMMIT")
expected_exec = subprocess.check_output(
    ["git","log","-1","--format=%H","--",str(PLAN.relative_to(ROOT))],
    cwd=ROOT,text=True,
).strip()
if x.get("execution_commit") != expected_exec:
    errors.append("EXECUTION_COMMIT")
if sha(code_raw) != plan["frozen_results"]["code_result"]["sha256"]:
    errors.append("CODE_RESULT_PIN")
if sha(fly_raw) != plan["frozen_results"]["fly_result"]["sha256"]:
    errors.append("FLY_RESULT_PIN")
if x.get("policies") != ["Code-9","Fly-1"]:
    errors.append("POLICIES")
if x.get("frozen_pair") != {
    "condition":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"
}:
    errors.append("FROZEN_PAIR")
if x.get("episodes") != 448 or x.get("fresh_child_runs") != 896:
    errors.append("RUN_COUNTS")
if x.get("hybrid_retained") is not False or x.get("locked_data_generated_or_inspected") is not False:
    errors.append("BOUNDARY")
# Reconstruct all contestant-visible DEV tape hashes directly.
contestant = ROOT / "data/processed/lab002_s20_dev/contestant"
manifest = json.loads((contestant/"manifest.json").read_bytes())
obs = (contestant/"observations.jsonl").read_bytes()
lines = obs.splitlines(keepends=True)
if len(lines) != 448*256 or len(manifest.get("episodes",[])) != 448:
    errors.append("DEV_SHAPE")
expected_tapes = []
if not errors:
    for ordinal, entry in enumerate(manifest["episodes"]):
        tape = b"".join(lines[ordinal*256:(ordinal+1)*256])
        digest = sha(tape)
        if (
            entry.get("presentation_ordinal") != ordinal
            or entry.get("ticks") != 256
            or entry.get("sha256") != digest
        ):
            errors.append(f"DEV_MANIFEST_{ordinal}")
            break
        expected_tapes.append(digest)

code_hashes = code["configurations"][9]["episode_action_sha256"]
fly_hashes = fly["configurations"][1]["episode_action_sha256"]
runs = x.get("runs",[])
if len(runs) != 448:
    errors.append("RUN_ROWS")

lane = {"code_lane_0":0,"code_lane_1":0,"fly_lane_0":0,"fly_lane_1":0}
code_cpu=[]; fly_cpu=[]; code_rss=[]; fly_rss=[]
code_wall=[]; fly_wall=[]; code_e2e_cpu=[]; fly_e2e_cpu=[]; code_e2e_wall=[]; fly_e2e_wall=[]
code_cpuq=fly_cpuq=0
for i,row in enumerate(runs):
    if row.get("ordinal") != i:
        errors.append(f"ORDINAL_{i}")
        continue
    if i < len(expected_tapes) and row.get("tape_sha256") != expected_tapes[i]:
        errors.append(f"TAPE_SHA_{i}")
    expected_code_lane = i & 1
    expected_fly_lane = 1 - expected_code_lane
    if row["code"]["lane"] != expected_code_lane or row["fly"]["lane"] != expected_fly_lane:
        errors.append(f"LANE_{i}")
    lane[f"code_lane_{row['code']['lane']}"] += 1
    lane[f"fly_lane_{row['fly']['lane']}"] += 1
    if row["code"]["action_sha256"] != code_hashes[i]:
        errors.append(f"CODE_ACTION_{i}")
    if row["fly"]["action_sha256"] != fly_hashes[i]:
        errors.append(f"FLY_ACTION_{i}")
    for policy in ("code","fly"):
        r = row[policy]["resource"]
        if r.get("input_sha256") != row["tape_sha256"] or r.get("consumed_sha256") != row["tape_sha256"]:
            errors.append(f"{policy.upper()}_PARITY_{i}")
        if r.get("affinity_mask") != 1 or not r.get("identity",{}).get("is_app_container"):
            errors.append(f"{policy.upper()}_ISOLATION_{i}")
        if r.get("process_cpu_seconds",999) > 0.1 or r.get("peak_rss_bytes",999999999) > 67108864:
            errors.append(f"{policy.upper()}_HARD_RESOURCE_{i}")
        expected_e2e = row["encoder"]["encoder_cpu_seconds"] + r["process_cpu_seconds"]
        if abs(row[policy]["end_to_end_cpu_seconds"] - expected_e2e) > 1e-12:
            errors.append(f"{policy.upper()}_E2E_CPU_{i}")
        if row[policy]["end_to_end_wall_seconds"] < r["monotonic_wall_seconds"]:
            errors.append(f"{policy.upper()}_E2E_WALL_{i}")
    cr=row["code"]["resource"]; fr=row["fly"]["resource"]
    code_cpu.append(cr["process_cpu_seconds"]); fly_cpu.append(fr["process_cpu_seconds"])
    code_rss.append(cr["peak_rss_bytes"]); fly_rss.append(fr["peak_rss_bytes"])
    code_wall.append(cr["monotonic_wall_seconds"]); fly_wall.append(fr["monotonic_wall_seconds"])
    code_e2e_cpu.append(row["code"]["end_to_end_cpu_seconds"]); fly_e2e_cpu.append(row["fly"]["end_to_end_cpu_seconds"])
    code_e2e_wall.append(row["code"]["end_to_end_wall_seconds"]); fly_e2e_wall.append(row["fly"]["end_to_end_wall_seconds"])
    code_cpuq += int(bool(cr["cpu_qualified"])); fly_cpuq += int(bool(fr["cpu_qualified"]))
if lane != plan["lane_assignment"]["expected_balance"] or lane != x.get("lane_balance"):
    errors.append("LANE_BALANCE")

summary = x.get("summary",{})
if summary.get("runs") != 448:
    errors.append("SUMMARY_RUNS")
if summary.get("parity") != {"all_tape_sha_equal":True,"all_consumed_sha_equal":True}:
    errors.append("SUMMARY_PARITY")
for policy, cpu, rss, wall, e2ecpu, e2ewall, cpuq in (
    ("code",code_cpu,code_rss,code_wall,code_e2e_cpu,code_e2e_wall,code_cpuq),
    ("fly",fly_cpu,fly_rss,fly_wall,fly_e2e_cpu,fly_e2e_wall,fly_cpuq),
):
    s=summary.get("policies",{}).get(policy,{})
    expected={
        "episodes":448,
        "max_child_cpu_seconds":max(cpu),
        "max_peak_rss_bytes":max(rss),
        "max_child_wall_seconds":max(wall),
        "max_end_to_end_cpu_seconds":max(e2ecpu),
        "max_end_to_end_wall_seconds":max(e2ewall),
        "cpu_qualified_episodes":cpuq,
        "all_one_core":True,
        "all_input_consumed_hash_match":True,
        "all_appcontainer":True,
    }
    if s != expected:
        errors.append("SUMMARY_"+policy.upper())

cpu_comparison_qualified = code_cpuq == 448 and fly_cpuq == 448
if summary.get("cpu_comparison_qualified") != cpu_comparison_qualified:
    errors.append("CPU_QUALIFICATION")
if cpu_comparison_qualified:
    expected_note="QUALIFIED"
else:
    expected_note="UNQUALIFIED: frozen Protocol V1 forbids comparative CPU claims"
if summary.get("cpu_comparison_note") != expected_note:
    errors.append("CPU_NOTE")

# All five canonical DEV files remain pinned.
for item in plan["development_files"]:
    payload=(ROOT/item["path"]).read_bytes()
    if len(payload)!=item["bytes"] or sha(payload)!=item["sha256"]:
        errors.append("POSTRUN_DEV_PIN_"+item["path"])

# Recompute deterministic harness hash over all result fields except the hash.
det={k:v for k,v in x.items() if k!="deterministic_harness_sha256"}
det_sha=sha(json.dumps(det,sort_keys=True,separators=(",",":")).encode())
if det_sha != x.get("deterministic_harness_sha256"):
    errors.append("HARNESS_HASH")
stderr_lines=[line for line in STDERR.read_text(encoding="utf-8").splitlines() if line.strip()]
seen=[]
pat=re.compile(r"^S60 DEV shared replay (\d{3})/448$")
for line in stderr_lines:
    m=pat.match(line)
    if not m:
        errors.append("STDERR_UNEXPECTED")
        break
    seen.append(int(m.group(1)))
if seen != list(range(32,449,32)):
    errors.append("STDERR_SEQUENCE")

stdout_obj=json.loads(STDOUT.read_bytes())
if (
    stdout_obj.get("episodes") != 448
    or stdout_obj.get("fresh_child_runs") != 896
    or stdout_obj.get("lane_balance") != lane
    or stdout_obj.get("summary") != summary
    or stdout_obj.get("deterministic_harness_sha256") != det_sha
):
    errors.append("STDOUT_SUMMARY")

tracked=subprocess.check_output(
    ["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True
).strip()

out={
    "schema_version":1,
    "decision_id":"D-160",
    "result_bytes":len(raw),
    "result_sha256":sha(raw),
    "execution_commit":x.get("execution_commit"),
    "implementation_commit":x.get("implementation_commit"),
    "episodes":len(runs),
    "fresh_child_runs":x.get("fresh_child_runs"),
    "lane_balance":lane,
    "code_action_hashes_match":not any(e.startswith("CODE_ACTION_") for e in errors),
    "fly_action_hashes_match":not any(e.startswith("FLY_ACTION_") for e in errors),
    "all_input_consumed_parity":not any("_PARITY_" in e for e in errors),
    "max_code_child_cpu_seconds":max(code_cpu),
    "max_fly_child_cpu_seconds":max(fly_cpu),
    "max_code_peak_rss_bytes":max(code_rss),
    "max_fly_peak_rss_bytes":max(fly_rss),
    "code_cpu_qualified_episodes":code_cpuq,
    "fly_cpu_qualified_episodes":fly_cpuq,
    "cpu_comparison_qualified":cpu_comparison_qualified,
    "recomputed_harness_sha256":det_sha,
    "hybrid_retained":x.get("hybrid_retained"),
    "locked_data_generated_or_inspected":x.get("locked_data_generated_or_inspected"),
    "tracked_worktree_clean":tracked=="",
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
}
print(json.dumps(out,indent=2,sort_keys=True))
