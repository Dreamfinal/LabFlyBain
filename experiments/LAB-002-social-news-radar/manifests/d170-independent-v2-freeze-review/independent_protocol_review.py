from pathlib import Path
import hashlib, json, subprocess, sys

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
D168 = ROOT / "experiments/LAB-002-social-news-radar/manifests/d168-owner-authorize-v2-recovery/checkpoint.json"
SPEC = ROOT / "experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/protocol-v2.json"
CP169 = ROOT / "experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/checkpoint.json"
STATE = ROOT / "current_state.md"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

auth = json.loads(D168.read_bytes())
spec = json.loads(SPEC.read_bytes())
cp = json.loads(CP169.read_bytes())
state = STATE.read_text(encoding="utf-8")
errors=[]

if auth.get("owner_decision") != "AUTHORIZE_VERSIONED_RECOVERY_V2":
    errors.append("OWNER_AUTHORITY")
if auth.get("authorized_recovery",{}).get("cpu_hard_ceiling_seconds") != 600.0:
    errors.append("OWNER_CPU_CEILING")
if auth.get("historical_protocol") != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1":
    errors.append("HISTORICAL_PROTOCOL_AUTH")

if spec.get("protocol_id") != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("V2_PROTOCOL_ID")
if spec.get("protocol_status") != "FROZEN_RECOVERY_RULES":
    errors.append("V2_STATUS")
if spec.get("owner_authority_commit") != "42a43b8":
    errors.append("OWNER_AUTHORITY_COMMIT")
if spec.get("v2_change_set",{}).get("child_process_cpu_hard_ceiling_seconds") != 600.0:
    errors.append("V2_CPU_CEILING")
if spec.get("frozen_unchanged_science",{}).get("child_peak_rss_hard_ceiling_bytes") != 67108864:
    errors.append("RSS_CEILING")
if spec.get("frozen_unchanged_science",{}).get("condition_A") != {"code_index":9,"fly_index":1}:
    errors.append("PAIR_A")
if spec.get("frozen_unchanged_science",{}).get("condition_B") != "NOT_MATCHED":
    errors.append("PAIR_B")
for key in ("no_retuning","no_reselection","no_rematching","no_hybrid","one_pass_only","manual_rerun_prohibited"):
    if spec.get("frozen_unchanged_science",{}).get(key) is not True:
        errors.append("UNCHANGED_"+key.upper())
if spec.get("frozen_unchanged_science",{}).get("tick_watchdog_seconds") != 10.0:
    errors.append("TICK_WATCHDOG")
if spec.get("frozen_unchanged_science",{}).get("tick_watchdog_role") != "fail-closed hang/safety watchdog; not a scientific latency budget":
    errors.append("TICK_WATCHDOG_ROLE")
if spec.get("frozen_unchanged_science",{}).get("hard_ceiling_breach_disposition") != "INVALID":
    errors.append("HARD_BREACH_DISPOSITION")

allowed_changes={
    "protocol_id",
    "child_process_cpu_hard_ceiling_seconds",
    "locked_batch_ids",
    "locked_commitment_domain",
    "locked_prng_master_domain",
    "fresh_locked_secret_and_batch_material",
}
if set(spec.get("v2_change_set",{}).get("changed_fields",[])) != allowed_changes:
    errors.append("CHANGE_SET")

cust=spec.get("v2_locked_custody",{})
if cust.get("batch_ids") != ["LAB002-V2-LOCKED-A","LAB002-V2-LOCKED-B"]:
    errors.append("V2_BATCH_IDS")
if cust.get("commitment_domain_utf8_nul") != "LabFlyBain/LAB-002/V2/locked-seed-commit/v1\\0":
    errors.append("V2_COMMITMENT_DOMAIN")
if cust.get("prng_master_domain_utf8_nul") != "LabFlyBain/LAB-002/V2/prng-master/v1\\0":
    errors.append("V2_PRNG_DOMAIN")
for key in ("secrets_evaluator_only_outside_git_shared_workspace","commitments_before_generation","fresh_v2_batches_required"):
    if cust.get(key) is not True:
        errors.append("CUSTODY_"+key.upper())
if cust.get("v1_batches_or_secrets_reused") is not False:
    errors.append("V1_REUSE")
if cust.get("reveal_only_after_v2_tape_output_analysis_hashes_sealed") is not True:
    errors.append("REVEAL_RULE")

hist=spec.get("historical_v1",{})
if hist.get("disposition") != "INVALID":
    errors.append("V1_DISPOSITION")
if hist.get("observed_code9_cpu_seconds") != 0.109375 or hist.get("cpu_hard_ceiling_seconds") != 0.1:
    errors.append("V1_FAILURE_PRESERVATION")
if hist.get("d164_authority_consumed") is not True:
    errors.append("V1_AUTHORITY_CONSUMED")
if hist.get("v1_locked_batches_reused") is not False or hist.get("v1_secrets_reused") is not False:
    errors.append("V1_REUSE_HISTORICAL")

for item in spec.get("pinned_historical_artifacts",[]):
    payload=(ROOT/item["path"]).read_bytes()
    if len(payload)!=item["bytes"] or sha(payload)!=item["sha256"]:
        errors.append("PIN_"+item["path"])

boundary=spec.get("freeze_boundary",{})
expected_boundary={
    "v2_protocol_frozen":True,
    "v2_source_implemented":False,
    "v2_secrets_generated":False,
    "v2_commitments_published":False,
    "v2_locked_batches_generated":False,
    "v2_locked_execution_started":False,
    "s80_open":False,
}
if boundary != expected_boundary:
    errors.append("FREEZE_BOUNDARY")

if cp.get("v2_cpu_hard_ceiling_seconds") != 600.0 or cp.get("v2_rss_hard_ceiling_bytes") != 67108864:
    errors.append("CHECKPOINT_LIMITS")
if cp.get("fresh_v2_batch_ids") != ["LAB002-V2-LOCKED-A","LAB002-V2-LOCKED-B"]:
    errors.append("CHECKPOINT_BATCH_IDS")

if "active_protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1" not in state:
    errors.append("PRE_REVIEW_ACTIVE_PROTOCOL_BOUNDARY")

scope=subprocess.check_output(
    ["git","diff","--name-only","42a43b8..333273c","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope:
    errors.append("D168_D169_SCIENTIFIC_DIFF")

tracked=subprocess.check_output(["git","ls-files"],cwd=ROOT,text=True).splitlines()
v2_locked_hits=[p for p in tracked if "LAB002-V2-LOCKED-" in p or "v2-locked-" in p.lower()]
if v2_locked_hits:
    errors.append("V2_LOCKED_ARTIFACT_PRE_REVIEW")

out={
    "schema_version":1,
    "decision_id":"D-170",
    "reviewed_commit":"333273c",
    "owner_authority_valid":auth.get("owner_decision")=="AUTHORIZE_VERSIONED_RECOVERY_V2",
    "v2_protocol_id":spec.get("protocol_id"),
    "v2_cpu_hard_ceiling_seconds":spec.get("v2_change_set",{}).get("child_process_cpu_hard_ceiling_seconds"),
    "v2_rss_hard_ceiling_bytes":spec.get("frozen_unchanged_science",{}).get("child_peak_rss_hard_ceiling_bytes"),
    "allowed_change_set_exact":set(spec.get("v2_change_set",{}).get("changed_fields",[]))==allowed_changes,
    "frozen_pair":spec.get("frozen_unchanged_science",{}).get("condition_A"),
    "condition_B":spec.get("frozen_unchanged_science",{}).get("condition_B"),
    "fresh_v2_batch_ids":cust.get("batch_ids"),
    "historical_v1_invalid_preserved":hist.get("disposition")=="INVALID" and hist.get("d164_authority_consumed") is True,
    "d168_to_d169_src_scripts_tests_data_diff":scope,
    "pre_review_v2_locked_artifacts":v2_locked_hits,
    "errors":errors,
    "verdict":"PASS_ACCEPT_V2_FREEZE" if not errors else "FAIL_REVIEW",
}
print(json.dumps(out,indent=2,sort_keys=True))
