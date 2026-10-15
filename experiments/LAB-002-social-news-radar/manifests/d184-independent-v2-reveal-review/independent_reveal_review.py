from pathlib import Path
import hashlib, json, subprocess, sys

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "src"))
import lab002_synthetic_s20 as s20

REVEAL = ROOT / "experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal/reveal.json"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/run-plan.json"
D180 = ROOT / "experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation"

COMMIT_DOMAIN = b"LabFlyBain/LAB-002/V2/locked-seed-commit/v1\0"
PRNG_DOMAIN = b"LabFlyBain/LAB-002/V2/prng-master/v1\0"
BATCHES = (("LAB002-V2-LOCKED-A","A"),("LAB002-V2-LOCKED-B","B"))

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def jline(obj) -> bytes:
    return (
        json.dumps(
            obj, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ) + "\n"
    ).encode("utf-8")

reveal_raw = REVEAL.read_bytes()
reveal = json.loads(reveal_raw)
plan = json.loads(PLAN.read_bytes())
errors=[]
summaries={}

if sha(reveal_raw) != "b6d1a5f7e23a43dc62439135d065283fa8841a5b07b0f535b4b28d591f2c5f53":
    errors.append("REVEAL_HASH")
if reveal.get("decision_id") != "D-183":
    errors.append("REVEAL_DECISION")
if reveal.get("protocol_id") != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("REVEAL_PROTOCOL")
if reveal.get("reveal_authority_commit") != "89c4769":
    errors.append("REVEAL_AUTHORITY")

rows={r["batch_id"]:r for r in reveal.get("batches",[])}
if set(rows) != {b for b,_ in BATCHES}:
    errors.append("BATCH_SET")

seeds=[]; salts=[]; masters=[]
for bid,suffix in BATCHES:
    row=rows[bid]
    try:
        seed=bytes.fromhex(row["seed_hex"])
        salt=bytes.fromhex(row["salt_hex"])
    except Exception:
        errors.append("HEX_"+suffix)
        continue
    seeds.append(seed); salts.append(salt)
    if len(seed) < 32 or len(salt) != 32:
        errors.append("SECRET_SHAPE_"+suffix)

    commitment=sha(COMMIT_DOMAIN + bid.encode("utf-8") + b"\0" + salt + seed)
    master_bytes=hashlib.sha256(
        PRNG_DOMAIN + bid.encode("utf-8") + b"\0" + salt + seed
    ).digest()
    master=int.from_bytes(master_bytes[:8],"little")
    masters.append(master)
    if commitment != plan["seed_commitments"][bid]:
        errors.append("PLAN_COMMITMENT_"+suffix)
    if commitment != row.get("commitment_sha256"):
        errors.append("REVEAL_COMMITMENT_"+suffix)
    if f"0x{master:016X}" != row.get("prng_master_hex"):
        errors.append("REVEAL_MASTER_"+suffix)

    # Independent regeneration using the frozen S20 generator only.
    episodes=s20.generate_dev_split(master,bid)
    if len(episodes)!=448:
        errors.append("EPISODE_COUNT_"+suffix)
    order=s20.presentation_order(master)
    by_addr={(e.sidecar["family_index"],e.sidecar["episode_index"]):e for e in episodes}
    visible=bytearray()
    truth=[]
    for ordinal,address in enumerate(order):
        ep=by_addr[address]
        visible.extend(ep.tape)
        sc=dict(ep.sidecar)
        sc["presentation_ordinal"]=ordinal
        truth.append(sc)
    visible_bytes=bytes(visible)
    truth_bytes=b"".join(jline(x) for x in truth)

    seal=json.loads((D180/f"generation-{suffix}-seal.json").read_bytes())
    if sha(visible_bytes) != seal["visible_sha256"]:
        errors.append("VISIBLE_"+suffix)
    if sha(truth_bytes) != seal["truth_sha256"]:
        errors.append("TRUTH_"+suffix)
    if len(visible_bytes) != seal["visible_bytes"]:
        errors.append("VISIBLE_BYTES_"+suffix)
    if len(truth_bytes) != seal["truth_bytes"]:
        errors.append("TRUTH_BYTES_"+suffix)

    # Independently validate deterministic repeat at tape-hash level.
    repeat=s20.generate_dev_split(master,bid)
    if [e.tape_sha256 for e in episodes] != [e.tape_sha256 for e in repeat]:
        errors.append("REGEN_"+suffix)

    summaries[bid]={
        "commitment_sha256":commitment,
        "prng_master_hex":f"0x{master:016X}",
        "visible_sha256":sha(visible_bytes),
        "truth_sha256":sha(truth_bytes),
        "episodes":len(episodes),
        "rows":len(episodes)*256,
    }

if len(seeds)==2 and seeds[0]==seeds[1]:
    errors.append("SEED_REUSED")
if len(salts)==2 and salts[0]==salts[1]:
    errors.append("SALT_REUSED")
if len(masters)==2 and masters[0]==masters[1]:
    errors.append("MASTER_COLLISION")

# Ordering and boundary checks.
for anc in ("89c4769","fe55385"):
    if subprocess.run(
        ["git","merge-base","--is-ancestor",anc,"HEAD"],cwd=ROOT,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE
    ).returncode != 0:
        errors.append("ANCESTOR_"+anc)

scope=subprocess.check_output(
    ["git","diff","--name-only","89c4769..fe55385","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope:
    errors.append("D182_D183_SCIENTIFIC_DIFF")

status=subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,text=True).strip()

out={
    "schema_version":1,
    "decision_id":"D-184",
    "reviewed_commit":"fe55385",
    "reveal_file_sha256":sha(reveal_raw),
    "batches":summaries,
    "fresh_seeds_distinct":len(seeds)==2 and seeds[0]!=seeds[1],
    "fresh_salts_distinct":len(salts)==2 and salts[0]!=salts[1],
    "derived_masters_distinct":len(masters)==2 and masters[0]!=masters[1],
    "d182_to_d183_src_scripts_tests_data_diff":scope,
    "clean_review_worktree":status=="",
    "controller_rerun":False,
    "locked_quality_metrics_computed":False,
    "s80_inference_computed":False,
    "errors":errors,
    "verdict":"PASS_ACCEPT_D183_REVEAL_REPRODUCIBILITY" if not errors else "FAIL_REVIEW",
}
print(json.dumps(out,indent=2,sort_keys=True))
