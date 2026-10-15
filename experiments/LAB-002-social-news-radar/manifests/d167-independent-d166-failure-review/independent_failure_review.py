from pathlib import Path
import json, re, subprocess, sys

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
FAIL = ROOT / "experiments/LAB-002-social-news-radar/manifests/d166-s70-locked-execution-invalid/failure.json"
CP = ROOT / "experiments/LAB-002-social-news-radar/manifests/d166-s70-locked-execution-invalid/checkpoint.json"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d164-s70-commitment-freeze/run-plan.json"
PROTO = ROOT / "experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D124.md"
ISO = ROOT / "src/lab002_synthetic_isolation.py"
S70 = ROOT / "src/lab002_s70_locked.py"

f = json.loads(FAIL.read_bytes())
cp = json.loads(CP.read_bytes())
plan = json.loads(PLAN.read_bytes())
proto = PROTO.read_text(encoding="utf-8")
iso = ISO.read_text(encoding="utf-8")
s70 = S70.read_text(encoding="utf-8")
errors=[]

# Preserved observation / checkpoint consistency.
if f.get("decision_id")!="D-166" or cp.get("decision_id")!="D-166":
    errors.append("DECISION_ID")
if f.get("failure_reason")!="EPISODE_CPU_LIMIT_EXCEEDED":
    errors.append("FAILURE_REASON")
if f.get("failure_class")!="lab002_synthetic_isolation.ChildFailure":
    errors.append("FAILURE_CLASS")
if f.get("failing_policy")!="Code-9":
    errors.append("FAILING_POLICY_RECORD")
if abs(f.get("observed_process_cpu_seconds",0)-0.109375)>1e-12:
    errors.append("OBSERVED_CPU_RECORD")
if abs(f.get("hard_ceiling_seconds",0)-0.1)>1e-12:
    errors.append("CEILING_RECORD")
if f.get("process_exit_code")!=1 or f.get("attempt_ordinal")!=1:
    errors.append("ATTEMPT_RECORD")
if f.get("one_pass_authority_consumed") is not True:
    errors.append("ONE_PASS_CONSUMED_RECORD")
if f.get("accepted_run_output_exists") is not False or f.get("run_A_seal_exists") is not False:
    errors.append("A_ATOMIC_OUTPUT_RECORD")
if f.get("batch_B_execution_started") is not False or f.get("run_B_output_exists") is not False or f.get("run_B_seal_exists") is not False:
    errors.append("B_BOUNDARY_RECORD")
if f.get("secret_seed_salt_revealed") is not False or f.get("prng_master_revealed") is not False:
    errors.append("SECRET_REVEAL_RECORD")
if f.get("s80_analysis_started") is not False or f.get("no_locked_quality_metrics_computed") is not True:
    errors.append("S80_RECORD")

# Frozen plan independently proves no-rerun and immutable hard ceiling.
execution=plan.get("execution",{})
if execution.get("one_pass_only") is not True:
    errors.append("PLAN_ONE_PASS")
if execution.get("manual_rerun_prohibited") is not True:
    errors.append("PLAN_NO_RERUN")
if execution.get("child_cpu_hard_ceiling_seconds") != 0.1:
    errors.append("PLAN_CPU_CEILING")
if plan.get("condition") != {"name":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"}:
    errors.append("PLAN_PAIR")
if plan.get("locked_batches_generated") is not False or plan.get("locked_execution_started") is not False:
    errors.append("PLAN_PREFLIGHT_BOUNDARY")

# Frozen protocol and executable isolation source independently classify the failure.
if "CPU must be <=100 ms/episode" not in proto or "A hard ceiling breach is invalid" not in proto:
    errors.append("PROTOCOL_RESOURCE_RULE")
if "Any schema, generator, isolation, split, hash, or hard resource-ceiling violation is `INVALID`" not in proto:
    errors.append("PROTOCOL_INVALID_RULE")
if not re.search(r"CPU_LIMIT_SECONDS\s*=\s*0\.100", iso):
    errors.append("SOURCE_CPU_LIMIT")
if iso.count('EPISODE_CPU_LIMIT_EXCEEDED') < 2:
    errors.append("SOURCE_FAIL_CLOSED_PATHS")

# S70 pair future ordering supports the recorded Code attribution.
code_pos=s70.find("code_actions, code_resource, code_done = fc.result()")
fly_pos=s70.find("fly_actions, fly_resource, fly_done = ff.result()")
if code_pos < 0 or fly_pos < 0 or code_pos >= fly_pos:
    errors.append("S70_FUTURE_ORDER")

# D165 generation seals are preserved and still match D166 checkpoint pins.
sealA=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d165-s70-locked-generation/generation-A-seal.json").read_bytes())
sealB=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d165-s70-locked-generation/generation-B-seal.json").read_bytes())
if sealA.get("visible_sha256") != cp.get("batch_A",{}).get("visible_sha256"):
    errors.append("GEN_A_VISIBLE_PIN")
if sealA.get("truth_sha256") != cp.get("batch_A",{}).get("truth_sha256"):
    errors.append("GEN_A_TRUTH_PIN")
if sealB.get("visible_sha256") != cp.get("batch_B",{}).get("visible_sha256"):
    errors.append("GEN_B_VISIBLE_PIN")
if sealB.get("truth_sha256") != cp.get("batch_B",{}).get("truth_sha256"):
    errors.append("GEN_B_TRUTH_PIN")

# Accepted run/output/reveal artifacts are absent from committed Git evidence.
tracked=subprocess.check_output(["git","ls-files"],cwd=ROOT,text=True).splitlines()
forbidden_names=[
    "actions-resources.json",
    "run-A-seal.json","run-B-seal.json",
    "S70-analysis-input-manifest.json",
    "seed-reveal","secret-reveal","locked-seed-reveal",
]
tracked_hits=[p for p in tracked if any(name.lower() in p.lower() for name in forbidden_names)]
if tracked_hits:
    errors.append("COMMITTED_ACCEPTED_OR_REVEAL_ARTIFACT")

# No scientific source/data change after generation seal commit and before D166 docs commit.
scope=subprocess.check_output(
    ["git","diff","--name-only","f516289..d9345cd","--","src","scripts","tests","data"],
    cwd=ROOT,text=True,
).strip()
if scope:
    errors.append("D165_D166_SCIENTIFIC_DIFF")

out={
    "schema_version":1,
    "decision_id":"D-167",
    "reviewed_commit":"d9345cd",
    "preserved_failure_observation":{
        "failure_class":f.get("failure_class"),
        "failure_reason":f.get("failure_reason"),
        "observed_process_cpu_seconds":f.get("observed_process_cpu_seconds"),
        "hard_ceiling_seconds":f.get("hard_ceiling_seconds"),
        "failing_policy":f.get("failing_policy"),
        "attempt_ordinal":f.get("attempt_ordinal"),
    },
    "independently_verified":{
        "plan_one_pass_only":execution.get("one_pass_only"),
        "plan_manual_rerun_prohibited":execution.get("manual_rerun_prohibited"),
        "plan_cpu_hard_ceiling_seconds":execution.get("child_cpu_hard_ceiling_seconds"),
        "protocol_hard_breach_is_invalid":(
            "A hard ceiling breach is invalid" in proto
            and "hard resource-ceiling violation is `INVALID`" in proto
        ),
        "source_cpu_limit_0_100":bool(re.search(r"CPU_LIMIT_SECONDS\s*=\s*0\.100", iso)),
        "source_fail_closed_paths":iso.count("EPISODE_CPU_LIMIT_EXCEEDED"),
        "s70_code_future_observed_before_fly_future":code_pos >= 0 and fly_pos > code_pos,
        "generation_A_seal_preserved":sealA.get("visible_sha256")==cp.get("batch_A",{}).get("visible_sha256"),
        "generation_B_seal_preserved":sealB.get("visible_sha256")==cp.get("batch_B",{}).get("visible_sha256"),
        "committed_accepted_or_reveal_artifacts":tracked_hits,
        "d165_to_d166_src_scripts_tests_data_diff":scope,
    },
    "observation_trust_boundary":"The numeric 0.109375s failure is a preserved process observation in D166 evidence; D167 does not rerun locked controllers and instead independently verifies that the frozen plan/source/protocol require INVALID + no same-plan retry for that observation.",
    "errors":errors,
    "verdict":"PASS_ACCEPT_D166_INVALID_CLASSIFICATION" if not errors else "FAIL_REVIEW",
}
print(json.dumps(out,indent=2,sort_keys=True))
