from pathlib import Path
import json, sys

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/"src"))

import lab002_synthetic_isolation as isolation
from lab002_s60_shared import load_dev_tapes, load_frozen_pair
from lab002_s70_v2 import V2SharedRunnerPool, run_locked_episode, V2_CPU_LIMIT_SECONDS

tapes=load_dev_tapes(ROOT)
pair=load_frozen_pair(ROOT)
indices=[0,1,223,447]
rows=[]
before=isolation.CPU_LIMIT_SECONDS
with V2SharedRunnerPool() as runner:
    inside=isolation.CPU_LIMIT_SECONDS
    summary=runner.isolation_summary
    for ordinal in indices:
        item=tapes[ordinal]
        code_lane=ordinal&1
        fly_lane=1-code_lane
        row=run_locked_episode(
            runner,item.tape,code_lane=code_lane,fly_lane=fly_lane
        )
        if row["code"]["action_sha256"]!=pair.code_action_hashes[ordinal]:
            raise SystemExit(f"CODE_ACTION_{ordinal}")
        if row["fly"]["action_sha256"]!=pair.fly_action_hashes[ordinal]:
            raise SystemExit(f"FLY_ACTION_{ordinal}")
        rows.append({
            "ordinal":ordinal,
            "tape_sha256":row["tape_sha256"],
            "code_action_sha256":row["code"]["action_sha256"],
            "fly_action_sha256":row["fly"]["action_sha256"],
            "code_cpu_seconds":row["code"]["resource"]["process_cpu_seconds"],
            "fly_cpu_seconds":row["fly"]["resource"]["process_cpu_seconds"],
            "code_rss_bytes":row["code"]["resource"]["peak_rss_bytes"],
            "fly_rss_bytes":row["fly"]["resource"]["peak_rss_bytes"],
            "code_lane":code_lane,
            "fly_lane":fly_lane,
        })
after=isolation.CPU_LIMIT_SECONDS

errors=[]
if before!=0.1: errors.append("V1_LIMIT_BEFORE")
if inside!=V2_CPU_LIMIT_SECONDS: errors.append("V2_LIMIT_INSIDE")
if after!=0.1: errors.append("V1_LIMIT_RESTORE")
if summary.get("child_cpu_hard_ceiling_seconds")!=600.0: errors.append("SUMMARY_LIMIT")
if any(r["code_cpu_seconds"]>600 or r["fly_cpu_seconds"]>600 for r in rows): errors.append("CPU_LIMIT")
if any(r["code_rss_bytes"]>67108864 or r["fly_rss_bytes"]>67108864 for r in rows): errors.append("RSS_LIMIT")

print(json.dumps({
    "schema_version":1,
    "decision_id":"D-173",
    "dev_only":True,
    "ordinals":indices,
    "rows":rows,
    "cpu_limit_before":before,
    "cpu_limit_inside_v2":inside,
    "cpu_limit_after":after,
    "v2_isolation_summary":summary,
    "action_hashes_match_frozen_dev":not errors,
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
},indent=2,sort_keys=True))
