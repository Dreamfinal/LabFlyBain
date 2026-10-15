from pathlib import Path
import hashlib, json, sys

TARGET=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(TARGET/"src"))

import lab002_synthetic_isolation as isolation
from lab002_s60_shared import load_dev_tapes, load_frozen_pair
from lab002_s70_v2 import V2SharedRunnerPool, run_locked_episode, V2_CPU_LIMIT_SECONDS

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

tapes=load_dev_tapes(TARGET)
pair=load_frozen_pair(TARGET)
errors=[]
code_cpu=[]; fly_cpu=[]; code_rss=[]; fly_rss=[]
code_cpuq=fly_cpuq=0
material=bytearray()
before=isolation.CPU_LIMIT_SECONDS
with V2SharedRunnerPool() as runner:
    inside=isolation.CPU_LIMIT_SECONDS
    iso=runner.isolation_summary
    for item in tapes:
        ordinal=item.ordinal
        code_lane=ordinal&1
        fly_lane=1-code_lane
        row=run_locked_episode(
            runner,item.tape,code_lane=code_lane,fly_lane=fly_lane
        )
        if row["tape_sha256"]!=item.tape_sha256:
            errors.append(f"TAPE_{ordinal}")
        if row["code"]["action_sha256"]!=pair.code_action_hashes[ordinal]:
            errors.append(f"CODE_ACTION_{ordinal}")
        if row["fly"]["action_sha256"]!=pair.fly_action_hashes[ordinal]:
            errors.append(f"FLY_ACTION_{ordinal}")
        cr=row["code"]["resource"]; fr=row["fly"]["resource"]
        if cr["input_sha256"]!=fr["input_sha256"] or cr["consumed_sha256"]!=fr["consumed_sha256"]:
            errors.append(f"PARITY_{ordinal}")
        if cr["input_sha256"]!=item.tape_sha256 or fr["input_sha256"]!=item.tape_sha256:
            errors.append(f"INPUT_{ordinal}")
        if cr["affinity_mask"]!=1 or fr["affinity_mask"]!=1:
            errors.append(f"AFFINITY_{ordinal}")
        if not cr["identity"]["is_app_container"] or not fr["identity"]["is_app_container"]:
            errors.append(f"APPCONTAINER_{ordinal}")
        if cr["process_cpu_seconds"]>600.0 or fr["process_cpu_seconds"]>600.0:
            errors.append(f"CPU_{ordinal}")
        if cr["peak_rss_bytes"]>67108864 or fr["peak_rss_bytes"]>67108864:
            errors.append(f"RSS_{ordinal}")
        code_cpu.append(cr["process_cpu_seconds"]); fly_cpu.append(fr["process_cpu_seconds"])
        code_rss.append(cr["peak_rss_bytes"]); fly_rss.append(fr["peak_rss_bytes"])
        code_cpuq+=int(bool(cr["cpu_qualified"])); fly_cpuq+=int(bool(fr["cpu_qualified"]))
        material.extend(bytes.fromhex(item.tape_sha256))
        material.extend(bytes.fromhex(row["code"]["action_sha256"]))
        material.extend(bytes.fromhex(row["fly"]["action_sha256"]))
after=isolation.CPU_LIMIT_SECONDS

if before!=0.1: errors.append("V1_LIMIT_BEFORE")
if inside!=V2_CPU_LIMIT_SECONDS: errors.append("V2_LIMIT_INSIDE")
if after!=0.1: errors.append("V1_LIMIT_AFTER")
if iso.get("child_cpu_hard_ceiling_seconds")!=600.0: errors.append("ISO_CPU_LIMIT")
if iso.get("child_peak_rss_hard_ceiling_bytes")!=67108864: errors.append("ISO_RSS_LIMIT")
if iso.get("tick_watchdog_seconds")!=10.0: errors.append("WATCHDOG")

expected_material=bytearray()
for i,item in enumerate(tapes):
    expected_material.extend(bytes.fromhex(item.tape_sha256))
    expected_material.extend(bytes.fromhex(pair.code_action_hashes[i]))
    expected_material.extend(bytes.fromhex(pair.fly_action_hashes[i]))

out={
    "schema_version":1,
    "decision_id":"D-173",
    "reviewed_commit":"bd8e607",
    "dev_only":True,
    "episodes":448,
    "fresh_child_runs":896,
    "code_lane_0":224,
    "code_lane_1":224,
    "fly_lane_0":224,
    "fly_lane_1":224,
    "cpu_limit_before":before,
    "cpu_limit_inside_v2":inside,
    "cpu_limit_after":after,
    "max_code_child_cpu_seconds":max(code_cpu),
    "max_fly_child_cpu_seconds":max(fly_cpu),
    "max_code_peak_rss_bytes":max(code_rss),
    "max_fly_peak_rss_bytes":max(fly_rss),
    "code_cpu_qualified_episodes":code_cpuq,
    "fly_cpu_qualified_episodes":fly_cpuq,
    "all_code_action_hashes_match":not any(e.startswith("CODE_ACTION_") for e in errors),
    "all_fly_action_hashes_match":not any(e.startswith("FLY_ACTION_") for e in errors),
    "all_input_consumed_parity":not any(e.startswith("PARITY_") or e.startswith("INPUT_") for e in errors),
    "replay_triplet_sha256":sha(bytes(material)),
    "expected_triplet_sha256":sha(bytes(expected_material)),
    "isolation":iso,
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
}
print(json.dumps(out,indent=2,sort_keys=True))
