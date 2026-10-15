from pathlib import Path
import hashlib, json, subprocess, sys

ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[4]
IMPL="bd8e607"
FINAL="0246498"
BASE="8ed97aa"

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

errors=[]

# Accepted V2 protocol and D173 evidence.
proto=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/protocol-v2.json").read_bytes())
cp=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/checkpoint.json").read_bytes())
tests=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/tests.json").read_bytes())
replay=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/full-dev-replay.json").read_bytes())

if proto.get("protocol_id")!="LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("PROTOCOL_ID")
if proto["v2_change_set"]["child_process_cpu_hard_ceiling_seconds"]!=600.0:
    errors.append("PROTOCOL_CPU_LIMIT")
if proto["frozen_unchanged_science"]["child_peak_rss_hard_ceiling_bytes"]!=67108864:
    errors.append("PROTOCOL_RSS_LIMIT")
if cp.get("implementation_commit")!=IMPL:
    errors.append("CHECKPOINT_IMPLEMENTATION_COMMIT")
if cp.get("v2_cpu_hard_ceiling_seconds")!=600.0:
    errors.append("CHECKPOINT_CPU_LIMIT")
if tests.get("overall")!="PASS_PENDING_D174_INDEPENDENT_REVIEW":
    errors.append("D173_TEST_DISPOSITION")

# Source blob pins in D173 checkpoint.
for item in cp.get("implementation_files",[]):
    blob=subprocess.check_output(["git","cat-file","blob",f"{IMPL}:{item['path']}"],cwd=ROOT)
    blob_id=subprocess.check_output(["git","rev-parse",f"{IMPL}:{item['path']}"],cwd=ROOT,text=True).strip()
    if len(blob)!=item["bytes"] or sha(blob)!=item["sha256"] or blob_id!=item["git_blob_sha1"]:
        errors.append("IMPLEMENTATION_PIN_"+item["path"])

# D173 implementation commit may add only these new implementation/evidence-source files.
expected_added=sorted([
    "experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/dev_execution_probe.py",
    "scripts/lab002_s70_v2.py",
    "src/lab002_s70_v2.py",
    "tests/synthetic_attention_s70_v2/test_protocol_v2.py",
])
diff_lines=subprocess.check_output(
    ["git","diff","--name-status",f"{BASE}..{IMPL}","--","src","scripts","tests","data","experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/dev_execution_probe.py"],
    cwd=ROOT,text=True
).splitlines()
added=[]
bad_diff=[]
for line in diff_lines:
    status,path=line.split("\t",1)
    if status=="A":
        added.append(path.replace("\\","/"))
    else:
        bad_diff.append(line)
if sorted(added)!=expected_added or bad_diff:
    errors.append("IMPLEMENTATION_SCOPE")

# Frozen historical scientific files must remain unchanged through final D173.
frozen=[
    "src/lab002_synthetic_s20.py",
    "src/lab002_synthetic_isolation.py",
    "src/lab002_code_s40.py",
    "src/lab002_fly_s50.py",
    "src/lab002_s60_shared.py",
    "src/lab002_s70_locked.py",
    "scripts/lab002_s60.py",
    "scripts/lab002_s70.py",
]
frozen_diff=subprocess.check_output(
    ["git","diff","--name-only",f"{BASE}..{FINAL}","--",*frozen],
    cwd=ROOT,text=True
).strip()
if frozen_diff:
    errors.append("FROZEN_V1_FILE_DRIFT")

# Static minimal-change audit of the V2 adapter.
src=(ROOT/"src/lab002_s70_v2.py").read_text(encoding="utf-8")
required=[
    'PROTOCOL_ID = "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2"',
    "V2_CPU_LIMIT_SECONDS = 600.0",
    "V1_CPU_LIMIT_SECONDS = 0.100",
    "RSS_LIMIT_BYTES = 64 * 1024 * 1024",
    'COMMIT_DOMAIN = b"LabFlyBain/LAB-002/V2/locked-seed-commit/v1\\0"',
    'PRNG_DOMAIN = b"LabFlyBain/LAB-002/V2/prng-master/v1\\0"',
    'BATCH_IDS = ("LAB002-V2-LOCKED-A", "LAB002-V2-LOCKED-B")',
    "_isolation.CPU_LIMIT_SECONDS = V2_CPU_LIMIT_SECONDS",
    'if resource["process_cpu_seconds"] > V2_CPU_LIMIT_SECONDS:',
    'if resource["peak_rss_bytes"] > RSS_LIMIT_BYTES:',
    'out["tick_watchdog_seconds"] = _isolation.TICK_TIMEOUT_SECONDS',
]
for token in required:
    if token not in src:
        errors.append("SOURCE_TOKEN_"+token[:24])
if src.count("_isolation.CPU_LIMIT_SECONDS = self._v2_old_cpu_limit") < 2:
    errors.append("CPU_LIMIT_RESTORE_PATHS")
if "from lab002_s60_shared import SharedRunnerPool, frozen_sources" not in src:
    errors.append("FROZEN_PAIR_SOURCE_IMPORT")

# Independently recompute the expected full-DEV triplet digest from raw contestant bytes
# and frozen D150/D155 action hashes; do not import the V2 adapter.
contestant=ROOT/"data/processed/lab002_s20_dev/contestant"
manifest=json.loads((contestant/"manifest.json").read_bytes())
obs=(contestant/"observations.jsonl").read_bytes()
lines=obs.splitlines(keepends=True)
code=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json").read_bytes())
fly=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json").read_bytes())
code_hashes=code["configurations"][9]["episode_action_sha256"]
fly_hashes=fly["configurations"][1]["episode_action_sha256"]
material=bytearray()
if len(lines)!=448*256 or len(manifest.get("episodes",[]))!=448:
    errors.append("DEV_SHAPE")
else:
    for ordinal,entry in enumerate(manifest["episodes"]):
        tape=b"".join(lines[ordinal*256:(ordinal+1)*256])
        tape_sha=sha(tape)
        if entry.get("presentation_ordinal")!=ordinal or entry.get("sha256")!=tape_sha:
            errors.append(f"DEV_TAPE_{ordinal}")
            break
        material.extend(bytes.fromhex(tape_sha))
        material.extend(bytes.fromhex(code_hashes[ordinal]))
        material.extend(bytes.fromhex(fly_hashes[ordinal]))
expected_triplet=sha(bytes(material))

if replay.get("verdict")!="PASS" or replay.get("errors")!=[]:
    errors.append("D173_REPLAY_VERDICT")
if replay.get("episodes")!=448 or replay.get("fresh_child_runs")!=896:
    errors.append("D173_REPLAY_COUNTS")
if replay.get("cpu_limit_before")!=0.1 or replay.get("cpu_limit_inside_v2")!=600.0 or replay.get("cpu_limit_after")!=0.1:
    errors.append("D173_REPLAY_LIMIT_SCOPE")
if not replay.get("all_code_action_hashes_match") or not replay.get("all_fly_action_hashes_match") or not replay.get("all_input_consumed_parity"):
    errors.append("D173_REPLAY_PARITY")
if replay.get("replay_triplet_sha256")!=expected_triplet or replay.get("expected_triplet_sha256")!=expected_triplet:
    errors.append("TRIPLET_DIGEST")
if replay.get("max_code_peak_rss_bytes",10**12)>67108864 or replay.get("max_fly_peak_rss_bytes",10**12)>67108864:
    errors.append("RSS_GATE")
if replay.get("max_code_child_cpu_seconds",10**12)>600 or replay.get("max_fly_child_cpu_seconds",10**12)>600:
    errors.append("CPU_GATE")

# Clean test transcript.
test_text=(ROOT/"experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/tests-clean.txt").read_text(encoding="utf-8")
if "Ran 5 tests" not in test_text or not test_text.rstrip().endswith("OK"):
    errors.append("TEST_TRANSCRIPT")

# No V2 custody/run artifacts should exist at D173.
tracked=subprocess.check_output(["git","ls-files"],cwd=ROOT,text=True).splitlines()
custody_markers=("d175-v2","v2-commitment-freeze","v2-locked-generation","v2-locked-execution","V2-analysis-input")
custody_hits=[p for p in tracked if any(m.lower() in p.lower() for m in custody_markers)]
if custody_hits:
    errors.append("EARLY_V2_CUSTODY_ARTIFACT")

out={
    "schema_version":1,
    "decision_id":"D-174",
    "reviewed_commit":FINAL,
    "implementation_commit":IMPL,
    "protocol_id":proto.get("protocol_id"),
    "v2_cpu_hard_ceiling_seconds":proto["v2_change_set"]["child_process_cpu_hard_ceiling_seconds"],
    "rss_hard_ceiling_bytes":proto["frozen_unchanged_science"]["child_peak_rss_hard_ceiling_bytes"],
    "implementation_added_files":sorted(added),
    "frozen_v1_file_diff":frozen_diff,
    "independently_recomputed_triplet_sha256":expected_triplet,
    "d173_replay_triplet_sha256":replay.get("replay_triplet_sha256"),
    "episodes":replay.get("episodes"),
    "fresh_child_runs":replay.get("fresh_child_runs"),
    "cpu_limit_scope":[replay.get("cpu_limit_before"),replay.get("cpu_limit_inside_v2"),replay.get("cpu_limit_after")],
    "all_code_action_hashes_match":replay.get("all_code_action_hashes_match"),
    "all_fly_action_hashes_match":replay.get("all_fly_action_hashes_match"),
    "all_input_consumed_parity":replay.get("all_input_consumed_parity"),
    "early_v2_custody_artifacts":custody_hits,
    "errors":errors,
    "verdict":"PASS_ACCEPT_V2_IMPLEMENTATION" if not errors else "FAIL_REVIEW",
}
print(json.dumps(out,indent=2,sort_keys=True))
