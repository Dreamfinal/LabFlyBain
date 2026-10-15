from pathlib import Path
import hashlib, json, subprocess, sys

ROOT=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/"src"))

import lab002_synthetic_s20 as s20
from lab002_s70_locked import build_material

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

errors=[]

# Scope / source audit.
scope=subprocess.check_output(
    ["git","diff","--name-only","bd8e607..c4a241b","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).splitlines()
if scope!=[
    "src/lab002_s70_v2.py",
    "tests/synthetic_attention_s70_v2/test_protocol_v2.py",
]:
    errors.append("CORRECTION_SCOPE")

if subprocess.check_output(
    ["git","diff","--name-only","c4a241b..3ac3dd5","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip():
    errors.append("POST_CORRECTION_SCIENTIFIC_DIFF")

src=(ROOT/"src/lab002_s70_v2.py").read_text(encoding="utf-8")
required=[
    'def _relabel_material_protocol_v2',
    'visible_manifest["protocol_id"] = PROTOCOL_ID',
    'truth_manifest["protocol_id"] = PROTOCOL_ID',
    'material = _relabel_material_protocol_v2(',
]
for token in required:
    if token not in src:
        errors.append("SOURCE_PATTERN:"+token)

# Independent manual materialization using frozen generator + historical build_material.
seed=bytes(range(32))
salt=bytes(range(32,64))
batch_id="LAB002-V2-LOCKED-A"
domain=b"LabFlyBain/LAB-002/V2/prng-master/v1\0"
master=int.from_bytes(
    hashlib.sha256(domain+batch_id.encode("utf-8")+b"\0"+salt+seed).digest()[:8],
    "little",
)
episodes=s20.generate_dev_split(master,batch_id)
base=build_material(episodes,master,batch_id,provenance={"review":"D178"})
manual_visible=dict(base["visible_manifest"])
manual_truth=dict(base["truth_manifest"])
manual_visible["protocol_id"]="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2"
manual_truth["protocol_id"]="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2"

proof=json.loads(
    (ROOT/"experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/metadata-bytes-proof.json").read_bytes()
)
if sha(base["visible_bytes"])!=proof["visible_sha256"]:
    errors.append("VISIBLE_HASH")
if sha(base["truth_bytes"])!=proof["truth_sha256"]:
    errors.append("TRUTH_HASH")
if proof.get("visible_bytes_identical") is not True or proof.get("truth_bytes_identical") is not True:
    errors.append("PROOF_BYTE_FLAGS")
if manual_visible.get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("MANUAL_VISIBLE_PROTOCOL")
if manual_truth.get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("MANUAL_TRUTH_PROTOCOL")
if base["visible_manifest"].get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1":
    errors.append("BASE_VISIBLE_PROTOCOL")
if base["truth_manifest"].get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1":
    errors.append("BASE_TRUTH_PROTOCOL")
if proof.get("quality",{}).get("episode_count")!=448 or proof.get("quality",{}).get("pair_checks")!=112:
    errors.append("QUALITY_COUNTS")

# Verify D177 DEV action probe against frozen D150/D155 evidence without rerunning controllers.
probe=json.loads(
    (ROOT/"experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/dev-execution-probe-clean.json").read_bytes()
)
code=json.loads(
    (ROOT/"experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json").read_bytes()
)
fly=json.loads(
    (ROOT/"experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json").read_bytes()
)
for row in probe["rows"]:
    i=row["ordinal"]
    if row["code_action_sha256"]!=code["configurations"][9]["episode_action_sha256"][i]:
        errors.append(f"CODE_ACTION_{i}")
    if row["fly_action_sha256"]!=fly["configurations"][1]["episode_action_sha256"][i]:
        errors.append(f"FLY_ACTION_{i}")
if probe.get("cpu_limit_before")!=0.1 or probe.get("cpu_limit_inside_v2")!=600.0 or probe.get("cpu_limit_after")!=0.1:
    errors.append("CPU_SCOPE")
if probe.get("errors")!=[] or probe.get("verdict")!="PASS":
    errors.append("PROBE_VERDICT")

# D175 commitment preservation and no generation boundary.
commitments=json.loads(
    (ROOT/"experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/commitments.json").read_bytes()
)
if commitments.get("commitments",{})!={
    "LAB002-V2-LOCKED-A":"2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007",
    "LAB002-V2-LOCKED-B":"07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95",
}:
    errors.append("COMMITMENTS")
d177=json.loads(
    (ROOT/"experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/checkpoint.json").read_bytes()
)
if d177.get("v2_locked_batches_generated") is not False or d177.get("secrets_revealed") is not False:
    errors.append("BOUNDARY")
if d177.get("d175_plan_blocked") is not True:
    errors.append("D175_PLAN_BOUNDARY")

out={
    "schema_version":1,
    "decision_id":"D-178",
    "reviewed_commit":"3ac3dd5",
    "correction_commit":"c4a241b",
    "correction_scope":scope,
    "independent_dummy":{
        "visible_sha256":sha(base["visible_bytes"]),
        "truth_sha256":sha(base["truth_bytes"]),
        "base_manifest_protocol_ids":[
            base["visible_manifest"].get("protocol_id"),
            base["truth_manifest"].get("protocol_id"),
        ],
        "manual_corrected_protocol_ids":[
            manual_visible.get("protocol_id"),
            manual_truth.get("protocol_id"),
        ],
        "episodes":len(episodes),
    },
    "dev_probe_ordinals":[r["ordinal"] for r in probe["rows"]],
    "dev_action_hashes_match_frozen":not any(e.startswith("CODE_ACTION_") or e.startswith("FLY_ACTION_") for e in errors),
    "cpu_scope":[probe.get("cpu_limit_before"),probe.get("cpu_limit_inside_v2"),probe.get("cpu_limit_after")],
    "d175_commitments_preserved":not any(e=="COMMITMENTS" for e in errors),
    "v2_locked_batches_generated":d177.get("v2_locked_batches_generated"),
    "secrets_revealed":d177.get("secrets_revealed"),
    "errors":errors,
    "verdict":"PASS_ACCEPT_D177_CORRECTION" if not errors else "FAIL_REVIEW",
}
print(json.dumps(out,indent=2,sort_keys=True))
