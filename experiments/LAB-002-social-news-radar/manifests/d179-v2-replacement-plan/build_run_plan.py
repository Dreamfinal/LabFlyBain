from pathlib import Path
import copy, hashlib, json, subprocess

ROOT=Path(__file__).resolve().parents[4]
BASE=ROOT/"experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/run-plan.json"
OUT=Path(__file__).with_name("run-plan.json")
IMPL="c4a241b"
REVIEW="63ea6c8"

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

def pin(commit,path):
    blob=git("cat-file","blob",f"{commit}:{path}")
    blob_id=git("rev-parse",f"{commit}:{path}").decode().strip()
    return {
        "path":path,
        "bytes":len(blob),
        "sha256":sha(blob),
        "git_blob_sha1":blob_id,
    }

def evidence_pin(commit,path):
    item=pin(commit,path)
    item["pin_commit"]=commit
    return item

plan=json.loads(BASE.read_bytes())
plan=copy.deepcopy(plan)
plan["decision_id"]="D-179"
plan["implementation_commit"]=IMPL
plan["d178_review_commit"]=REVIEW
plan["replaces_blocked_plan"]="D-175"
plan["d176_blocker_commit"]="4dae7ec"
plan["d177_correction_commit"]=IMPL
plan["d175_commitments_retained"]=True
plan["d175_plan_executable"]=False
plan["replacement_reason"]="D176 pre-generation V2 manifest protocol-label blocker corrected and independently accepted by D178."
plan["implementation_files"]=[
    pin(IMPL,"src/lab002_s70_v2.py"),
    pin(IMPL,"scripts/lab002_s70_v2.py"),
    pin(IMPL,"tests/synthetic_attention_s70_v2/test_protocol_v2.py"),
    pin(IMPL,"experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/dev_execution_probe.py"),
]
plan["replacement_evidence_files"]=[
    evidence_pin(REVIEW,"experiments/LAB-002-social-news-radar/manifests/d176-v2-pregeneration-blocker/checkpoint.json"),
    evidence_pin(REVIEW,"experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/checkpoint.json"),
    evidence_pin(REVIEW,"experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/metadata-bytes-proof.json"),
    evidence_pin(REVIEW,"experiments/LAB-002-social-news-radar/manifests/d178-independent-v2-manifest-correction-review/checkpoint.json"),
    evidence_pin(REVIEW,"experiments/LAB-002-social-news-radar/manifests/d178-independent-v2-manifest-correction-review/independent-review.json"),
]
plan["locked_batches_generated"]=False
plan["locked_execution_started"]=False
plan["secret_revealed"]=False
plan["s80_authorized"]=False
plan["next_action"]="Commit/push D179. Only after origin/main contains D179 may the two fresh V2 locked batches be generated exactly once from the still-secret D175 commitments. Seal generation hashes before controller execution."
OUT.write_text(json.dumps(plan,indent=2,sort_keys=True)+"\n",encoding="utf-8")
print(OUT)
