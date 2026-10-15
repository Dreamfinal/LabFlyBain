from pathlib import Path
import hashlib, json, subprocess, sys

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
RESULT = ROOT / "experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness/shared-dev-readiness.json"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d159-s60-dev-readiness-plan/run-plan.json"
CODE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"
FLY = ROOT / "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json"
CONTESTANT = ROOT / "data/processed/lab002_s20_dev/contestant"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

x = json.loads(RESULT.read_bytes())
plan = json.loads(PLAN.read_bytes())
code = json.loads(CODE.read_bytes())
fly = json.loads(FLY.read_bytes())
errors = []

# Frozen scope / execution pins.
if x.get("phase") != "S60 / BENCHMARK_READY" or x.get("purpose") != "DEV_SHARED_HARNESS_READINESS":
    errors.append("HEADER")
if x.get("policies") != ["Code-9", "Fly-1"]:
    errors.append("POLICIES")
if x.get("frozen_pair") != {"condition":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"}:
    errors.append("PAIR")
if x.get("hybrid_retained") is not False or x.get("locked_data_generated_or_inspected") is not False:
    errors.append("BOUNDARY")
if x.get("implementation_commit") != plan.get("implementation_commit"):
    errors.append("IMPLEMENTATION_COMMIT")
expected_exec = subprocess.check_output(
    ["git","log","-1","--format=%H","--",str(PLAN.relative_to(ROOT))],
    cwd=ROOT,text=True
).strip()
if x.get("execution_commit") != expected_exec:
    errors.append("EXECUTION_COMMIT")

# Recompute raw contestant-visible DEV tape identities.
manifest = json.loads((CONTESTANT / "manifest.json").read_bytes())
obs = (CONTESTANT / "observations.jsonl").read_bytes()
lines = obs.splitlines(keepends=True)
expected_tapes = []
if len(lines) != 448 * 256 or len(manifest.get("episodes", [])) != 448:
    errors.append("DEV_SHAPE")
else:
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
runs = x.get("runs", [])
if len(runs) != 448:
    errors.append("RUN_ROWS")
lane = {"code_lane_0":0,"code_lane_1":0,"fly_lane_0":0,"fly_lane_1":0}
code_cpu=[]; fly_cpu=[]; code_rss=[]; fly_rss=[]
code_wall=[]; fly_wall=[]; code_e2e_cpu=[]; fly_e2e_cpu=[]; code_e2e_wall=[]; fly_e2e_wall=[]
encoder_cpu=[]; encoder_wall=[]
code_cpuq=fly_cpuq=0

for i,row in enumerate(runs):
    if row.get("ordinal") != i:
        errors.append(f"ORDINAL_{i}")
        continue
    if i < len(expected_tapes) and row.get("tape_sha256") != expected_tapes[i]:
        errors.append(f"TAPE_{i}")
    if row["code"]["lane"] != (i & 1) or row["fly"]["lane"] != (1 - (i & 1)):
        errors.append(f"LANE_{i}")
    lane[f"code_lane_{row['code']['lane']}"] += 1
    lane[f"fly_lane_{row['fly']['lane']}"] += 1
    if row["code"]["action_sha256"] != code_hashes[i]:
        errors.append(f"CODE_ACTION_{i}")
    if row["fly"]["action_sha256"] != fly_hashes[i]:
        errors.append(f"FLY_ACTION_{i}")
    enc = row["encoder"]
    if enc["encoder_cpu_seconds"] < 0 or enc["encoder_wall_seconds"] < 0:
        errors.append(f"ENCODER_NEGATIVE_{i}")
    if enc["encoder_finished_perf_counter_ns"] < enc["encoder_started_perf_counter_ns"]:
        errors.append(f"ENCODER_ORDER_{i}")
    encoder_cpu.append(enc["encoder_cpu_seconds"])
    encoder_wall.append(enc["encoder_wall_seconds"])
    for policy in ("code","fly"):
        rr = row[policy]["resource"]
        if rr.get("input_sha256") != row["tape_sha256"] or rr.get("consumed_sha256") != row["tape_sha256"]:
            errors.append(f"{policy.upper()}_PARITY_{i}")
        if rr.get("affinity_mask") != 1 or not rr.get("identity",{}).get("is_app_container"):
            errors.append(f"{policy.upper()}_ISOLATION_{i}")
        if rr.get("process_cpu_seconds",999) > 0.1 or rr.get("peak_rss_bytes",999999999) > 67108864:
            errors.append(f"{policy.upper()}_HARD_RESOURCE_{i}")
        expected_e2e_cpu = enc["encoder_cpu_seconds"] + rr["process_cpu_seconds"]
        if abs(row[policy]["end_to_end_cpu_seconds"] - expected_e2e_cpu) > 1e-12:
            errors.append(f"{policy.upper()}_E2E_CPU_{i}")
        if row[policy]["end_to_end_wall_seconds"] < enc["encoder_wall_seconds"]:
            errors.append(f"{policy.upper()}_E2E_WALL_ENCODER_{i}")
        if row[policy]["end_to_end_wall_seconds"] < rr["monotonic_wall_seconds"]:
            errors.append(f"{policy.upper()}_E2E_WALL_CHILD_{i}")
    cr=row["code"]["resource"]; fr=row["fly"]["resource"]
    code_cpu.append(cr["process_cpu_seconds"]); fly_cpu.append(fr["process_cpu_seconds"])
    code_rss.append(cr["peak_rss_bytes"]); fly_rss.append(fr["peak_rss_bytes"])
    code_wall.append(cr["monotonic_wall_seconds"]); fly_wall.append(fr["monotonic_wall_seconds"])
    code_e2e_cpu.append(row["code"]["end_to_end_cpu_seconds"]); fly_e2e_cpu.append(row["fly"]["end_to_end_cpu_seconds"])
    code_e2e_wall.append(row["code"]["end_to_end_wall_seconds"]); fly_e2e_wall.append(row["fly"]["end_to_end_wall_seconds"])
    code_cpuq += int(bool(cr["cpu_qualified"])); fly_cpuq += int(bool(fr["cpu_qualified"]))

if lane != {"code_lane_0":224,"code_lane_1":224,"fly_lane_0":224,"fly_lane_1":224}:
    errors.append("LANE_BALANCE")
# Recompute summary and measurement qualification without importing S60 code.
summary = x.get("summary", {})
if summary.get("runs") != 448:
    errors.append("SUMMARY_RUNS")
if summary.get("parity") != {"all_tape_sha_equal":True,"all_consumed_sha_equal":True}:
    errors.append("SUMMARY_PARITY")

for policy, cpu, rss, wall, e2ecpu, e2ewall, cpuq in (
    ("code",code_cpu,code_rss,code_wall,code_e2e_cpu,code_e2e_wall,code_cpuq),
    ("fly",fly_cpu,fly_rss,fly_wall,fly_e2e_cpu,fly_e2e_wall,fly_cpuq),
):
    expected = {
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
    if summary.get("policies",{}).get(policy) != expected:
        errors.append("SUMMARY_"+policy.upper())

qualified = code_cpuq == 448 and fly_cpuq == 448
if summary.get("cpu_comparison_qualified") != qualified:
    errors.append("CPU_QUALIFICATION")
expected_note = "QUALIFIED" if qualified else "UNQUALIFIED: frozen Protocol V1 forbids comparative CPU claims"
if summary.get("cpu_comparison_note") != expected_note:
    errors.append("CPU_NOTE")

expected_contract = {
    "encoder":"canonical decode_tape measured once before both children",
    "encoder_cpu_clock":"time.process_time_ns",
    "encoder_wall_clock":"time.perf_counter_ns",
    "child_cpu":"GetProcessTimes launch-through-exit from inherited AppContainer runner",
    "child_wall":"monotonic child launch-through-exit from inherited AppContainer runner",
    "end_to_end_cpu":"encoder_cpu_seconds + child_process_cpu_seconds",
    "end_to_end_wall":"encoder start through each child completion",
    "peak_rss":"whole child peak working set",
    "cpu_qualification":"qualified only when >=20 positive steps and positive-step GCD <1ms",
}
if x.get("measurement_contract") != expected_contract:
    errors.append("MEASUREMENT_CONTRACT")

# Source/data pins are independently checked against Git blobs and current bytes.
for item in plan["implementation_files"]:
    blob = subprocess.check_output(["git","cat-file","blob",f"HEAD:{item['path']}"],cwd=ROOT)
    if len(blob) != item["bytes"] or sha(blob) != item["sha256"]:
        errors.append("SOURCE_PIN_"+item["path"])
for item in plan["development_files"]:
    payload=(ROOT/item["path"]).read_bytes()
    if len(payload) != item["bytes"] or sha(payload) != item["sha256"]:
        errors.append("DEV_PIN_"+item["path"])

det = {k:v for k,v in x.items() if k != "deterministic_harness_sha256"}
det_sha = sha(json.dumps(det,sort_keys=True,separators=(",",":")).encode())
if det_sha != x.get("deterministic_harness_sha256"):
    errors.append("HARNESS_HASH")

scope = subprocess.check_output(
    ["git","diff","--name-only","a6a9229..f9f7ead","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope:
    errors.append("D159_D160_SCIENTIFIC_DIFF")
result = {
    "schema_version":1,
    "decision_id":"D-161",
    "reviewed_root":str(ROOT),
    "reviewed_result_sha256":sha(RESULT.read_bytes()),
    "episodes":len(runs),
    "fresh_child_runs":x.get("fresh_child_runs"),
    "lane_balance":lane,
    "code_action_hashes_match":not any(e.startswith("CODE_ACTION_") for e in errors),
    "fly_action_hashes_match":not any(e.startswith("FLY_ACTION_") for e in errors),
    "all_input_consumed_parity":not any("_PARITY_" in e for e in errors),
    "max_encoder_cpu_seconds":max(encoder_cpu),
    "max_encoder_wall_seconds":max(encoder_wall),
    "max_code_child_cpu_seconds":max(code_cpu),
    "max_fly_child_cpu_seconds":max(fly_cpu),
    "max_code_end_to_end_cpu_seconds":max(code_e2e_cpu),
    "max_fly_end_to_end_cpu_seconds":max(fly_e2e_cpu),
    "max_code_peak_rss_bytes":max(code_rss),
    "max_fly_peak_rss_bytes":max(fly_rss),
    "code_cpu_qualified_episodes":code_cpuq,
    "fly_cpu_qualified_episodes":fly_cpuq,
    "cpu_comparison_qualified":qualified,
    "cpu_disposition":"QUALIFIED" if qualified else "UNQUALIFIED_NO_COMPARATIVE_CPU_CLAIM",
    "recomputed_harness_sha256":det_sha,
    "d159_to_d160_src_scripts_tests_data_diff":scope,
    "hybrid_retained":x.get("hybrid_retained"),
    "locked_data_generated_or_inspected":x.get("locked_data_generated_or_inspected"),
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
}
print(json.dumps(result,indent=2,sort_keys=True))
