from pathlib import Path
import hashlib, json, sys

ROOT=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(ROOT/"src"))

import lab002_synthetic_s20 as s20
from lab002_s70_locked import build_material
from lab002_s70_v2 import (
    BATCH_IDS, PROTOCOL_ID, V2LockedSecret, derive_prng_master,
    validate_locked_episodes, _relabel_material_protocol_v2,
)

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

secret=V2LockedSecret(BATCH_IDS[0],bytes(range(32,64)),bytes(range(32)))
master=derive_prng_master(secret)
episodes=s20.generate_dev_split(master,secret.batch_id)
quality=validate_locked_episodes(episodes,master,secret.batch_id)
base=build_material(episodes,master,secret.batch_id,provenance={"proof":"D177"})
fixed=_relabel_material_protocol_v2(base)

errors=[]
if fixed["visible_bytes"]!=base["visible_bytes"]: errors.append("VISIBLE_BYTES")
if fixed["truth_bytes"]!=base["truth_bytes"]: errors.append("TRUTH_BYTES")
if fixed["visible_manifest"].get("protocol_id")!=PROTOCOL_ID: errors.append("VISIBLE_PROTOCOL")
if fixed["truth_manifest"].get("protocol_id")!=PROTOCOL_ID: errors.append("TRUTH_PROTOCOL")
for key in base["visible_manifest"]:
    if key!="protocol_id" and fixed["visible_manifest"].get(key)!=base["visible_manifest"].get(key):
        errors.append("VISIBLE_MANIFEST_"+key)
for key in base["truth_manifest"]:
    if key!="protocol_id" and fixed["truth_manifest"].get(key)!=base["truth_manifest"].get(key):
        errors.append("TRUTH_MANIFEST_"+key)
if base["visible_manifest"].get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1":
    errors.append("BASE_VISIBLE_NOT_V1")
if base["truth_manifest"].get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1":
    errors.append("BASE_TRUTH_NOT_V1")
if quality.get("episode_count")!=448 or quality.get("pair_checks")!=112:
    errors.append("QUALITY_COUNTS")
repeats=s20.generate_dev_split(master,secret.batch_id)
if [e.tape_sha256 for e in episodes] != [e.tape_sha256 for e in repeats]:
    errors.append("REGEN")

print(json.dumps({
    "schema_version":1,
    "decision_id":"D-177",
    "reviewed_root":str(ROOT),
    "dummy_batch_id":BATCH_IDS[0],
    "visible_sha256":sha(base["visible_bytes"]),
    "truth_sha256":sha(base["truth_bytes"]),
    "visible_bytes_identical":fixed["visible_bytes"]==base["visible_bytes"],
    "truth_bytes_identical":fixed["truth_bytes"]==base["truth_bytes"],
    "base_manifest_protocol_ids":[
        base["visible_manifest"].get("protocol_id"),
        base["truth_manifest"].get("protocol_id"),
    ],
    "corrected_manifest_protocol_ids":[
        fixed["visible_manifest"].get("protocol_id"),
        fixed["truth_manifest"].get("protocol_id"),
    ],
    "quality":quality,
    "deterministic_regeneration_448_of_448":not any(e=="REGEN" for e in errors),
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
},indent=2,sort_keys=True))
