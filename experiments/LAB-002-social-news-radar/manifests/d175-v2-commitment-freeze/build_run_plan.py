from pathlib import Path
import hashlib, json, platform, subprocess, sys

ROOT=Path(__file__).resolve().parents[4]
HEAD="0829176"
IMPL="bd8e607"

def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT)

def sha(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

def pin(commit,path):
    blob=git("cat-file","blob",f"{commit}:{path}")
    blob_id=git("rev-parse",f"{commit}:{path}").decode().strip()
    return {
        "path":path,
        "pin_commit":commit,
        "bytes":len(blob),
        "sha256":sha(blob),
        "git_blob_sha1":blob_id,
    }

implementation_paths=[
    "src/lab002_s70_v2.py",
    "scripts/lab002_s70_v2.py",
    "tests/synthetic_attention_s70_v2/test_protocol_v2.py",
    "experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/dev_execution_probe.py",
]
frozen_paths=[
    "experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/protocol-v2.json",
    "experiments/LAB-002-social-news-radar/manifests/d174-independent-v2-implementation-review/checkpoint.json",
    "experiments/LAB-002-social-news-radar/manifests/d174-independent-v2-implementation-review/independent-implementation-review.json",
    "src/lab002_synthetic_s20.py",
    "src/lab002_synthetic_isolation.py",
    "src/lab002_code_s40.py",
    "src/lab002_fly_s50.py",
    "src/lab002_s60_shared.py",
    "src/lab002_s70_locked.py",
    "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json",
    "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json",
    "experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness/shared-dev-readiness.json",
    "experiments/LAB-002-social-news-radar/manifests/d166-s70-locked-execution-invalid/failure.json",
    "experiments/LAB-002-social-news-radar/manifests/d167-independent-d166-failure-review/independent-failure-review.json",
]

commitments={
    "LAB002-V2-LOCKED-A":"2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007",
    "LAB002-V2-LOCKED-B":"07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95",
}

plan={
    "schema_version":1,
    "decision_id":"D-175",
    "date":"2026-10-15",
    "timezone":"Asia/Bangkok",
    "experiment":"LAB-002-social-news-radar",
    "phase":"S70 / RUNNING",
    "protocol_id":"LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2",
    "purpose":"V2_LOCKED_A_B_ONE_PASS",
    "implementation_commit":IMPL,
    "d174_review_commit":HEAD,
    "batch_ids":["LAB002-V2-LOCKED-A","LAB002-V2-LOCKED-B"],
    "seed_commitments":commitments,
    "commitment_contract":{
        "domain_utf8_nul":"LabFlyBain/LAB-002/V2/locked-seed-commit/v1\\0",
        "formula":"SHA256(domain || UTF8(batch_id) || NUL || salt32 || seed>=32)",
        "salt_bytes":32,
        "seed_min_bytes":32,
        "commitments_before_generation":True,
    },
    "prng_master_contract":{
        "domain_utf8_nul":"LabFlyBain/LAB-002/V2/prng-master/v1\\0",
        "formula":"little-endian uint64(first 8 bytes SHA256(domain || UTF8(batch_id) || NUL || salt || seed))",
        "publish_master_before_reveal":False,
    },
    "secret_custody":{
        "storage":"external_local_evaluator_only_outside_repo",
        "custody_path_recorded_in_git":False,
        "git_contains_seed_or_salt":False,
        "contestant_context_contains_seed_or_salt":False,
        "v1_secrets_reused":False,
        "reveal_only_after_v2_tape_output_analysis_hashes_sealed":True,
    },
    "condition":{"name":"A","code_index":9,"fly_index":1,"condition_B":"NOT_MATCHED"},
    "generation":{
        "exactly_two_batches":True,
        "episodes_per_batch":448,
        "rows_per_batch":114688,
        "positives_per_batch":112,
        "positive_pairs_per_family":16,
        "replacement_topup_exclusion_prohibited":True,
        "generation_retry_prohibited":True,
        "split_namespace_equals_batch_id":True,
        "generator":"frozen lab002_synthetic_s20 addressed generator via V2 adapter",
        "presentation_order":"frozen presentation_order(master) Fisher-Yates",
        "validate_quality_and_pair_leakage":True,
        "deterministic_regeneration_448_of_448_required":True,
        "fresh_v2_batches":True,
        "v1_batches_reused":False,
    },
    "execution":{
        "frozen_pair_only":True,
        "code_index":9,
        "fly_index":1,
        "episodes_per_batch":448,
        "fresh_children_per_batch":896,
        "total_fresh_children_two_batches":1792,
        "lane_rule":"code_lane = presentation_ordinal % 2; fly_lane = 1 - code_lane",
        "one_pass_only":True,
        "manual_rerun_prohibited":True,
        "action_trace_retained_raw_256_bytes_per_policy_episode":True,
        "evaluator_truth_not_granted_to_controllers":True,
        "input_consumed_sha_parity_required":True,
        "appcontainer_identity_required":True,
        "one_core_required":True,
        "child_cpu_hard_ceiling_seconds":600.0,
        "child_peak_rss_hard_ceiling_bytes":67108864,
        "tick_watchdog_seconds":10.0,
        "tick_watchdog_role":"fail-closed hang/safety watchdog; not a scientific latency budget",
        "cpu_qualification":"at least 20 positive steps and positive-step GCD <1ms",
        "cpu_unqualified_disposition":"No comparative CPU claim; not itself a hard-ceiling failure.",
    },
    "sealing":{
        "generation_seal_before_execution":True,
        "seal_visible_and_truth_hashes":True,
        "seal_run_output_hashes":True,
        "seal_analysis_input_manifest_hash_before_secret_reveal":True,
        "no_s80_inference_in_s70":True,
    },
    "historical_v1":{
        "d166_invalid_preserved":True,
        "d164_authority_consumed":True,
        "v1_locked_material_reused":False,
        "v1_secrets_reused_or_revealed":False,
    },
    "implementation_files":[
        {k:v for k,v in pin(IMPL,p).items() if k!="pin_commit"}
        for p in implementation_paths
    ],
    "frozen_files":[pin(HEAD,p) for p in frozen_paths],
    "frozen_results":{
        "code_result_sha256":"5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3",
        "fly_result_sha256":"96870c12cbcadcc816cfdb47f59428e6417a0e9b9a87b108b01da06a3e46c9b5",
        "s60_result_sha256":"70fdcd1d848a5e04e15d52e6753af8265811aab4765ca67622d966d1febecbab",
    },
    "runtime":{
        "implementation":platform.python_implementation(),
        "version":platform.python_version(),
        "executable":sys.executable,
        "third_party":[],
    },
    "logical_external_outputs":{
        "generation":[
            "V2-LOCKED-A/contestant+evaluator",
            "V2-LOCKED-B/contestant+evaluator",
        ],
        "run_outputs":[
            "V2-LOCKED-A/actions-resources.json",
            "V2-LOCKED-B/actions-resources.json",
        ],
        "analysis_input_manifest":"S70-V2-analysis-input-manifest.json",
    },
    "locked_batches_generated":False,
    "locked_execution_started":False,
    "secret_revealed":False,
    "s80_authorized":False,
    "next_action":"Commit/push D175. Only after origin/main contains D175 may the two fresh V2 locked batches be generated exactly once from evaluator secrets. Seal generation hashes before controller execution.",
}
out=Path(__file__).with_name("run-plan.json")
out.write_text(json.dumps(plan,indent=2,sort_keys=True)+"\n",encoding="utf-8")
print(out)
