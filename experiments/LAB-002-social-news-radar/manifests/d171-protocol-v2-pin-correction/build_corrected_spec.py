from pathlib import Path
import copy, hashlib, json, subprocess

ROOT=Path(__file__).resolve().parents[4]
SRC=ROOT/"experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/protocol-v2.json"
OUT=Path(__file__).resolve().parent/"protocol-v2.json"
PIN_COMMIT="2d5c39e"

base=json.loads(SRC.read_bytes())
obj=copy.deepcopy(base)
obj["decision_id"]="D-171"
obj["protocol_status"]="FROZEN_RECOVERY_RULES_PIN_CORRECTED"
obj["correction"]={
    "from_decision":"D-169",
    "blocked_review":"D-170",
    "scope":"historical evidence pin representation only",
    "scientific_rule_change":False,
    "pin_base_commit":PIN_COMMIT,
    "pin_semantics":"Git-clean committed blob bytes, SHA-256 and Git blob SHA-1; never checkout/worktree bytes",
}
pins=[]
for item in base["pinned_historical_artifacts"]:
    path=item["path"]
    blob=subprocess.check_output(["git","cat-file","blob",f"{PIN_COMMIT}:{path}"],cwd=ROOT)
    blob_id=subprocess.check_output(["git","rev-parse",f"{PIN_COMMIT}:{path}"],cwd=ROOT,text=True).strip()
    pins.append({
        "path":path,
        "pin_commit":PIN_COMMIT,
        "bytes":len(blob),
        "sha256":hashlib.sha256(blob).hexdigest(),
        "git_blob_sha1":blob_id,
    })
obj["historical_pin_semantics"]="Git-clean committed blob bytes at pin_base_commit; verification must use git cat-file/rev-parse, not filesystem checkout bytes."
obj["pinned_historical_artifacts"]=pins
obj["next_action"]="Perform fresh independent D172 review. D172 must prove D169->D171 scientific semantics unchanged except pin representation/correction metadata and verify every historical pin from Git-clean blobs before V2 activation."
OUT.write_bytes((json.dumps(obj,indent=2,sort_keys=True)+"\n").encode("utf-8"))
