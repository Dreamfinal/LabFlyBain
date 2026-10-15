from pathlib import Path
import hashlib, json, subprocess, sys

ROOT=Path(__file__).resolve().parents[4]
BASE=ROOT/"experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal"
PLAN=ROOT/"experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/run-plan.json"
D180=ROOT/"experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation"
REVEAL=BASE/"reveal.json"

sys.path.insert(0,str(ROOT/"src"))
from lab002_s70_v2 import V2LockedSecret,seed_commitment,derive_prng_master,generate_locked_material

def sha(b:bytes)->str:
    return hashlib.sha256(b).hexdigest()

plan=json.loads(PLAN.read_bytes())
reveal=json.loads(REVEAL.read_bytes())
errors=[]
summaries={}

if reveal.get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("REVEAL_PROTOCOL")
if reveal.get("reveal_authority_commit")!="89c4769":
    errors.append("REVEAL_AUTHORITY")
if reveal.get("reveal_stage")!="POST_GENERATION_RUN_AND_ANALYSIS_INPUT_SEAL":
    errors.append("REVEAL_STAGE")
rows={x["batch_id"]:x for x in reveal.get("batches",[])}
if set(rows)!={"LAB002-V2-LOCKED-A","LAB002-V2-LOCKED-B"}:
    errors.append("REVEAL_BATCH_SET")

for bid,suffix in (("LAB002-V2-LOCKED-A","A"),("LAB002-V2-LOCKED-B","B")):
    row=rows[bid]
    try:
        seed=bytes.fromhex(row["seed_hex"]); salt=bytes.fromhex(row["salt_hex"])
    except Exception:
        errors.append("HEX_"+suffix); continue
    if len(seed)<32 or len(salt)!=32 or row.get("seed_bytes")!=len(seed) or row.get("salt_bytes")!=len(salt):
        errors.append("SHAPE_"+suffix)
    secret=V2LockedSecret(bid,salt,seed)
    commitment=seed_commitment(secret)
    master=derive_prng_master(secret)
    if commitment!=row.get("commitment_sha256") or commitment!=plan["seed_commitments"][bid]:
        errors.append("COMMITMENT_"+suffix)
    if f"0x{master:016X}"!=row.get("prng_master_hex"):
        errors.append("MASTER_"+suffix)

    seal=json.loads((D180/f"generation-{suffix}-seal.json").read_bytes())
    material=generate_locked_material(secret,provenance={"reveal_verification":"D183"})
    visible_sha=sha(material["visible_bytes"])
    truth_sha=sha(material["truth_bytes"])
    if visible_sha!=seal["visible_sha256"]:
        errors.append("VISIBLE_"+suffix)
    if truth_sha!=seal["truth_sha256"]:
        errors.append("TRUTH_"+suffix)
    if material["quality"]!=seal["quality"]:
        errors.append("QUALITY_STRUCT_"+suffix)
    if material["commitment"]!=commitment:
        errors.append("MATERIAL_COMMITMENT_"+suffix)
    if len(material["episode_hashes"])!=448:
        errors.append("EPISODE_COUNT_"+suffix)
    summaries[bid]={
        "commitment_sha256":commitment,
        "prng_master_hex":f"0x{master:016X}",
        "visible_sha256":visible_sha,
        "truth_sha256":truth_sha,
        "episodes":len(material["episode_hashes"]),
        "pair_checks":material["quality"].get("pair_checks"),
        "max_nuisance_balanced_accuracy":material["quality"].get("max_one_column_nuisance_balanced_accuracy"),
    }

if len(summaries)==2:
    vals=list(summaries.values())
    if vals[0]["visible_sha256"]==vals[1]["visible_sha256"]:
        errors.append("A_B_VISIBLE_IDENTICAL")
    if vals[0]["truth_sha256"]==vals[1]["truth_sha256"]:
        errors.append("A_B_TRUTH_IDENTICAL")

# Ensure sealed execution/analysis prerequisites are committed before reveal.
head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
if not head.startswith("89c4769"):
    errors.append("HEAD_NOT_D182")
analysis=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution/analysis-input-seal.json").read_bytes())
if analysis.get("analysis_input_manifest_sha256")!="de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2":
    errors.append("ANALYSIS_SEAL")

out={
    "schema_version":1,
    "decision_id":"D-183",
    "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2",
    "reviewed_reveal_authority_commit":"89c4769",
    "batches":summaries,
    "analysis_input_manifest_sha256":analysis.get("analysis_input_manifest_sha256"),
    "locked_quality_metrics_computed":False,
    "s80_inference_computed":False,
    "errors":errors,
    "verdict":"PASS_REVEAL_AND_REGENERATION" if not errors else "FAIL_REVEAL",
}
print(json.dumps(out,indent=2,sort_keys=True))
