from pathlib import Path
import copy, hashlib, json, subprocess, sys

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
D169 = ROOT / "experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/protocol-v2.json"
D171 = ROOT / "experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/protocol-v2.json"
D168 = ROOT / "experiments/LAB-002-social-news-radar/manifests/d168-owner-authorize-v2-recovery/checkpoint.json"
STATE = ROOT / "current_state.md"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

a=json.loads(D169.read_bytes())
b=json.loads(D171.read_bytes())
auth=json.loads(D168.read_bytes())
state=STATE.read_text(encoding="utf-8")
errors=[]

def scientific_view(obj):
    x=copy.deepcopy(obj)
    for key in (
        "decision_id","protocol_status","pinned_historical_artifacts",
        "next_action","correction","historical_pin_semantics",
    ):
        x.pop(key,None)
    return x

if scientific_view(a) != scientific_view(b):
    errors.append("SCIENTIFIC_SEMANTICS_DRIFT")

if b.get("decision_id")!="D-171":
    errors.append("CORRECTED_DECISION")
if b.get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("PROTOCOL_ID")
if b.get("v2_change_set",{}).get("child_process_cpu_hard_ceiling_seconds")!=600:
    errors.append("CPU_CEILING")
if b.get("frozen_unchanged_science",{}).get("child_peak_rss_hard_ceiling_bytes")!=67108864:
    errors.append("RSS_CEILING")
if b.get("frozen_unchanged_science",{}).get("condition_A")!={"code_index":9,"fly_index":1}:
    errors.append("PAIR_A")
if b.get("frozen_unchanged_science",{}).get("condition_B")!="NOT_MATCHED":
    errors.append("PAIR_B")

corr=b.get("correction",{})
if corr.get("scientific_rule_change") is not False:
    errors.append("CORRECTION_SCOPE")
if corr.get("pin_base_commit")!="2d5c39e":
    errors.append("PIN_BASE_COMMIT")
if "Git-clean committed blob" not in corr.get("pin_semantics",""):
    errors.append("PIN_SEMANTICS")

pin_errors=[]
for item in b.get("pinned_historical_artifacts",[]):
    path=item["path"]
    commit=item["pin_commit"]
    blob=subprocess.check_output(["git","cat-file","blob",f"{commit}:{path}"],cwd=ROOT)
    blob_id=subprocess.check_output(["git","rev-parse",f"{commit}:{path}"],cwd=ROOT,text=True).strip()
    if len(blob)!=item["bytes"] or sha(blob)!=item["sha256"] or blob_id!=item["git_blob_sha1"]:
        pin_errors.append(path)
if pin_errors:
    errors.append("GIT_CLEAN_PIN_MISMATCH")

if auth.get("owner_decision")!="AUTHORIZE_VERSIONED_RECOVERY_V2":
    errors.append("OWNER_AUTHORITY")
if auth.get("authorized_recovery",{}).get("cpu_hard_ceiling_seconds")!=600.0:
    errors.append("OWNER_CPU_CEILING")

boundary=b.get("freeze_boundary",{})
if boundary != {
    "s80_open":False,
    "v2_commitments_published":False,
    "v2_locked_batches_generated":False,
    "v2_locked_execution_started":False,
    "v2_protocol_frozen":True,
    "v2_secrets_generated":False,
    "v2_source_implemented":False,
}:
    errors.append("FREEZE_BOUNDARY")

if "active_protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1" not in state:
    errors.append("PRE_ACTIVATION_ACTIVE_PROTOCOL")

scope=subprocess.check_output(
    ["git","diff","--name-only","2d5c39e..a3833ec","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope:
    errors.append("D170_D171_SCIENTIFIC_DIFF")

processed=ROOT/"data/processed"
v2_data=(
    [str(p.relative_to(ROOT)) for p in processed.iterdir() if "v2" in p.name.lower() and "lab002" in p.name.lower()]
    if processed.exists() else []
)
if v2_data:
    errors.append("V2_LOCKED_DATA_PRE_ACTIVATION")

tracked=subprocess.check_output(["git","ls-files"],cwd=ROOT,text=True).splitlines()
secretish=[p for p in tracked if "v2-secret" in p.lower() or "v2-seed" in p.lower() or "v2-salt" in p.lower()]
if secretish:
    errors.append("V2_SECRET_ARTIFACT_IN_GIT")

out={
    "schema_version":1,
    "decision_id":"D-172",
    "reviewed_commit":"a3833ec",
    "scientific_semantics_equal_d169_d171":scientific_view(a)==scientific_view(b),
    "git_clean_pins_checked":len(b.get("pinned_historical_artifacts",[])),
    "git_clean_pin_errors":pin_errors,
    "owner_authority_valid":auth.get("owner_decision")=="AUTHORIZE_VERSIONED_RECOVERY_V2",
    "v2_cpu_hard_ceiling_seconds":b.get("v2_change_set",{}).get("child_process_cpu_hard_ceiling_seconds"),
    "v2_rss_hard_ceiling_bytes":b.get("frozen_unchanged_science",{}).get("child_peak_rss_hard_ceiling_bytes"),
    "frozen_pair":b.get("frozen_unchanged_science",{}).get("condition_A"),
    "condition_B":b.get("frozen_unchanged_science",{}).get("condition_B"),
    "d170_to_d171_src_scripts_tests_data_diff":scope,
    "v2_locked_data_pre_activation":v2_data,
    "v2_secret_artifacts_in_git":secretish,
    "errors":errors,
    "verdict":"PASS_ACCEPT_V2_FREEZE" if not errors else "FAIL_REVIEW",
}
print(json.dumps(out,indent=2,sort_keys=True))
