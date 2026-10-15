from pathlib import Path
import hashlib, json, sys

ROOT=Path(__file__).resolve().parents[4]
LOCKED=Path(sys.argv[1]).resolve()
SECRETS=Path(sys.argv[2]).resolve()
PLAN=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/run-plan.json").read_bytes())
BASE=ROOT/"experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation"
sys.path.insert(0,str(ROOT/"src"))
from lab002_s70_v2 import load_secret_file,seed_commitment,PROTOCOL_ID

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

errors=[]
summaries={}
for bid,suffix in (("LAB002-V2-LOCKED-A","A"),("LAB002-V2-LOCKED-B","B")):
    seal=json.loads((BASE/f"generation-{suffix}-seal.json").read_bytes())
    batch=LOCKED/suffix
    secret=load_secret_file(SECRETS/f"{suffix}.json")
    if secret.batch_id!=bid:
        errors.append(f"SECRET_BATCH_{suffix}")
    commitment=seed_commitment(secret)
    if commitment!=PLAN["seed_commitments"][bid] or commitment!=seal["seed_commitment"]:
        errors.append(f"COMMITMENT_{suffix}")
    if seal.get("protocol_id")!=PROTOCOL_ID:
        errors.append(f"SEAL_PROTOCOL_{suffix}")

    contestant=batch/"contestant"; evaluator=batch/"evaluator"
    visible=(contestant/"observations.jsonl").read_bytes()
    truth=(evaluator/"truth-sidecar.jsonl").read_bytes()
    cm=(contestant/"manifest.json").read_bytes()
    em=(evaluator/"manifest.json").read_bytes()
    internal=json.loads((evaluator/"generation-internal.json").read_bytes())

    checks=[
        (len(visible)==seal["visible_bytes"] and sha(visible)==seal["visible_sha256"],"VISIBLE"),
        (len(truth)==seal["truth_bytes"] and sha(truth)==seal["truth_sha256"],"TRUTH"),
        (sha(cm)==seal["contestant_manifest_sha256"],"CONTESTANT_MANIFEST"),
        (sha(em)==seal["evaluator_manifest_sha256"],"EVALUATOR_MANIFEST"),
    ]
    for ok,name in checks:
        if not ok:
            errors.append(f"{name}_{suffix}")

    cmj=json.loads(cm); emj=json.loads(em)
    if cmj.get("protocol_id")!=PROTOCOL_ID or emj.get("protocol_id")!=PROTOCOL_ID:
        errors.append(f"MANIFEST_PROTOCOL_{suffix}")
    if cmj.get("split_namespace")!=bid or emj.get("split_namespace")!=bid:
        errors.append(f"SPLIT_{suffix}")
    if cmj.get("episode_count")!=448 or cmj.get("rows")!=114688 or emj.get("records")!=448:
        errors.append(f"COUNTS_{suffix}")
    if cmj.get("sha256")!=seal["visible_sha256"] or emj.get("sha256")!=seal["truth_sha256"]:
        errors.append(f"MANIFEST_PAYLOAD_PIN_{suffix}")

    if internal.get("seed_commitment")!=commitment:
        errors.append(f"INTERNAL_COMMITMENT_{suffix}")
    if internal.get("visible_sha256")!=seal["visible_sha256"] or internal.get("truth_sha256")!=seal["truth_sha256"]:
        errors.append(f"INTERNAL_HASH_{suffix}")
    if internal.get("quality")!=seal["quality"]:
        errors.append(f"INTERNAL_QUALITY_{suffix}")
    if internal.get("deterministic_regeneration")!="448/448 identical tape hashes":
        errors.append(f"REGEN_{suffix}")

    if seal["quality"].get("roles")!={"positive":112,"paired_decoy":112,"background_negative":224}:
        errors.append(f"ROLES_{suffix}")
    if seal["quality"].get("pair_checks")!=112 or seal["quality"].get("prefix_witnesses")!=112:
        errors.append(f"QUALITY_COUNTS_{suffix}")
    if seal["quality"].get("max_one_column_nuisance_balanced_accuracy",1)>0.55:
        errors.append(f"LEAKAGE_{suffix}")

    summaries[bid]={
        "protocol_id":cmj.get("protocol_id"),
        "visible_bytes":len(visible),
        "visible_sha256":sha(visible),
        "truth_bytes":len(truth),
        "truth_sha256":sha(truth),
        "contestant_manifest_sha256":sha(cm),
        "evaluator_manifest_sha256":sha(em),
        "commitment_match":commitment==seal["seed_commitment"],
        "quality_pair_checks":seal["quality"].get("pair_checks"),
        "quality_max_balanced_accuracy":seal["quality"].get("max_one_column_nuisance_balanced_accuracy"),
    }

if summaries["LAB002-V2-LOCKED-A"]["visible_sha256"]==summaries["LAB002-V2-LOCKED-B"]["visible_sha256"]:
    errors.append("A_B_VISIBLE_IDENTICAL")
if summaries["LAB002-V2-LOCKED-A"]["truth_sha256"]==summaries["LAB002-V2-LOCKED-B"]["truth_sha256"]:
    errors.append("A_B_TRUTH_IDENTICAL")

print(json.dumps({
    "schema_version":1,
    "decision_id":"D-180",
    "protocol_id":PROTOCOL_ID,
    "batches":summaries,
    "secrets_read_only_for_commitment_check":True,
    "secret_bytes_emitted":False,
    "prng_master_emitted":False,
    "controller_execution_started":False,
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
},indent=2,sort_keys=True))
