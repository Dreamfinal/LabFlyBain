from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parents[4]
GEN_ROOT = Path(sys.argv[1]).resolve()
RUN_ROOT = Path(sys.argv[2]).resolve()
BASE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution"
GEN_BASE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/run-plan.json"

BATCHES = (
    ("LAB002-V2-LOCKED-A", "A"),
    ("LAB002-V2-LOCKED-B", "B"),
)
CPU_LIMIT = 600.0
RSS_LIMIT = 67108864

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def json_bytes(obj) -> bytes:
    return (
        json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")

plan = json.loads(PLAN.read_bytes())
errors = []
summaries = {}

if plan.get("protocol_id") != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
    errors.append("PLAN_PROTOCOL")
if plan.get("purpose") != "V2_LOCKED_A_B_ONE_PASS":
    errors.append("PLAN_PURPOSE")
if plan.get("condition") != {
    "name": "A", "code_index": 9, "fly_index": 1, "condition_B": "NOT_MATCHED"
}:
    errors.append("PLAN_CONDITION")
exe = plan.get("execution", {})
if exe.get("one_pass_only") is not True or exe.get("manual_rerun_prohibited") is not True:
    errors.append("PLAN_ONE_PASS")
if exe.get("child_cpu_hard_ceiling_seconds") != CPU_LIMIT:
    errors.append("PLAN_CPU_LIMIT")
if exe.get("child_peak_rss_hard_ceiling_bytes") != RSS_LIMIT:
    errors.append("PLAN_RSS_LIMIT")
for batch_id, suffix in BATCHES:
    gen_seal = json.loads((GEN_BASE / f"generation-{suffix}-seal.json").read_bytes())
    run_seal = json.loads((BASE / f"run-{suffix}-seal.json").read_bytes())

    contestant = GEN_ROOT / suffix / "contestant"
    observations = (contestant / "observations.jsonl").read_bytes()
    manifest_raw = (contestant / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)

    if manifest.get("protocol_id") != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2":
        errors.append(f"MANIFEST_PROTOCOL_{suffix}")
    if manifest.get("split_namespace") != batch_id:
        errors.append(f"MANIFEST_SPLIT_{suffix}")
    if (
        len(observations) != gen_seal.get("visible_bytes")
        or sha(observations) != gen_seal.get("visible_sha256")
        or manifest.get("sha256") != gen_seal.get("visible_sha256")
    ):
        errors.append(f"VISIBLE_PIN_{suffix}")
    if (
        manifest.get("episode_count") != 448
        or manifest.get("rows") != 114688
        or len(manifest.get("episodes", [])) != 448
    ):
        errors.append(f"VISIBLE_SHAPE_{suffix}")

    raw_path = RUN_ROOT / f"{suffix}-actions-resources.json"
    raw = raw_path.read_bytes()
    if len(raw) != run_seal.get("run_output_bytes") or sha(raw) != run_seal.get("run_output_sha256"):
        errors.append(f"RUN_OUTPUT_PIN_{suffix}")
    run = json.loads(raw)

    expected_top = {
        "schema_version": 1,
        "protocol_id": "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2",
        "phase": "S70 / RUNNING",
        "batch_id": batch_id,
        "condition": "A",
        "code_index": 9,
        "fly_index": 1,
        "episodes": 448,
        "fresh_child_runs": 896,
        "lane_balance": {
            "code_lane_0": 224, "code_lane_1": 224,
            "fly_lane_0": 224, "fly_lane_1": 224,
        },
        "hybrid_retained": False,
        "condition_B": "NOT_MATCHED",
    }
    for key, value in expected_top.items():
        if run.get(key) != value:
            errors.append(f"RUN_HEADER_{suffix}_{key}")

    iso = run.get("isolation", {})
    if (
        iso.get("protocol_id") != "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2"
        or iso.get("lanes") != 2
        or iso.get("no_capabilities_granted") is not True
        or iso.get("tape_or_truth_files_granted") is not False
        or iso.get("one_core_affinity_per_child") is not True
        or iso.get("child_cpu_hard_ceiling_seconds") != CPU_LIMIT
        or iso.get("child_peak_rss_hard_ceiling_bytes") != RSS_LIMIT
        or iso.get("tick_watchdog_seconds") != 10.0
    ):
        errors.append(f"ISOLATION_{suffix}")

    rows = run.get("runs", [])
    if len(rows) != 448:
        errors.append(f"RUN_ROWS_{suffix}")
        rows = []
    lines = observations.splitlines(keepends=True)
    if len(lines) != 448 * 256:
        errors.append(f"OBSERVATION_LINES_{suffix}")

    code_cpu = []
    fly_cpu = []
    code_rss = []
    fly_rss = []
    code_cpuq = 0
    fly_cpuq = 0
    for ordinal, row in enumerate(rows):
        if row.get("ordinal") != ordinal:
            errors.append(f"ORDINAL_{suffix}_{ordinal}")
            continue
        tape = b"".join(lines[ordinal * 256:(ordinal + 1) * 256])
        tape_sha = sha(tape)
        entry = manifest["episodes"][ordinal]
        if (
            entry.get("presentation_ordinal") != ordinal
            or entry.get("ticks") != 256
            or entry.get("bytes") != len(tape)
            or entry.get("sha256") != tape_sha
            or row.get("tape_sha256") != tape_sha
        ):
            errors.append(f"TAPE_{suffix}_{ordinal}")

        encoder = row.get("encoder", {})
        if (
            encoder.get("encoder_cpu_seconds", -1) < 0
            or encoder.get("encoder_wall_seconds", -1) < 0
            or encoder.get("encoder_finished_perf_counter_ns", -1)
            < encoder.get("encoder_started_perf_counter_ns", 0)
        ):
            errors.append(f"ENCODER_{suffix}_{ordinal}")

        for policy, expected_lane in (
            ("code", ordinal & 1),
            ("fly", 1 - (ordinal & 1)),
        ):
            item = row.get(policy, {})
            if item.get("lane") != expected_lane:
                errors.append(f"LANE_{suffix}_{ordinal}_{policy}")
            try:
                actions = bytes.fromhex(item.get("actions_hex", ""))
            except ValueError:
                actions = b""
            if len(actions) != 256 or any(v != 255 and not 0 <= v < 16 for v in actions):
                errors.append(f"ACTIONS_{suffix}_{ordinal}_{policy}")
            if sha(actions) != item.get("action_sha256"):
                errors.append(f"ACTION_SHA_{suffix}_{ordinal}_{policy}")

            res = item.get("resource", {})
            if (
                res.get("lane") != expected_lane
                or res.get("input_sha256") != tape_sha
                or res.get("consumed_sha256") != tape_sha
                or res.get("affinity_mask") != 1
                or res.get("exit_code") != 0
                or not res.get("identity", {}).get("is_app_container")
                or res.get("process_cpu_seconds", CPU_LIMIT + 1) > CPU_LIMIT
                or res.get("peak_rss_bytes", RSS_LIMIT + 1) > RSS_LIMIT
            ):
                errors.append(f"RESOURCE_{suffix}_{ordinal}_{policy}")
            expected_e2e = (
                encoder.get("encoder_cpu_seconds", 0)
                + res.get("process_cpu_seconds", 0)
            )
            if abs(item.get("end_to_end_cpu_seconds", -1) - expected_e2e) > 1e-12:
                errors.append(f"E2E_CPU_{suffix}_{ordinal}_{policy}")
            if item.get("end_to_end_wall_seconds", -1) < res.get("monotonic_wall_seconds", 0):
                errors.append(f"E2E_WALL_{suffix}_{ordinal}_{policy}")

        cr = row["code"]["resource"]
        fr = row["fly"]["resource"]
        code_cpu.append(cr["process_cpu_seconds"])
        fly_cpu.append(fr["process_cpu_seconds"])
        code_rss.append(cr["peak_rss_bytes"])
        fly_rss.append(fr["peak_rss_bytes"])
        code_cpuq += int(bool(cr["cpu_qualified"]))
        fly_cpuq += int(bool(fr["cpu_qualified"]))

    gates = run_seal.get("resource_gates", {})
    recomputed_gates = {
        "max_code_child_cpu_seconds": max(code_cpu) if code_cpu else None,
        "max_fly_child_cpu_seconds": max(fly_cpu) if fly_cpu else None,
        "max_code_peak_rss_bytes": max(code_rss) if code_rss else None,
        "max_fly_peak_rss_bytes": max(fly_rss) if fly_rss else None,
        "code_cpu_qualified_episodes": code_cpuq,
        "fly_cpu_qualified_episodes": fly_cpuq,
        "cpu_comparison_qualified": code_cpuq == 448 and fly_cpuq == 448,
        "cpu_hard_ceiling_seconds": CPU_LIMIT,
        "rss_hard_ceiling_bytes": RSS_LIMIT,
    }
    if gates != recomputed_gates:
        errors.append(f"RESOURCE_SEAL_{suffix}")

    forbidden_keys = {
        "target", "target_id", "family_index", "sidecar",
        "macro_recall", "route_fraction", "false_requests",
        "winner", "continuation", "dominance",
    }
    def walk_keys(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                yield k
                yield from walk_keys(v)
        elif isinstance(obj, list):
            for v in obj:
                yield from walk_keys(v)
    bad = sorted({k for k in walk_keys(run) if k in forbidden_keys})
    if bad:
        errors.append(f"FORBIDDEN_SCIENTIFIC_FIELDS_{suffix}:{','.join(bad)}")

    summaries[batch_id] = {
        "run_output_bytes": len(raw),
        "run_output_sha256": sha(raw),
        "visible_sha256": gen_seal["visible_sha256"],
        "truth_sha256_from_presealed_generation_only": gen_seal["truth_sha256"],
        "resource_gates": recomputed_gates,
    }
analysis = json.loads((BASE / "analysis-input-seal.json").read_bytes())
expected_manifest = {
    "schema_version": 1,
    "protocol_id": "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2",
    "phase": "S70 / RUNNING",
    "condition": "A",
    "code_index": 9,
    "fly_index": 1,
    "condition_B": "NOT_MATCHED",
    "batches": [
        {
            "batch_id": batch_id,
            "seed_commitment": json.loads(
                (GEN_BASE / f"generation-{suffix}-seal.json").read_bytes()
            )["seed_commitment"],
            "visible_sha256": json.loads(
                (GEN_BASE / f"generation-{suffix}-seal.json").read_bytes()
            )["visible_sha256"],
            "truth_sha256": json.loads(
                (GEN_BASE / f"generation-{suffix}-seal.json").read_bytes()
            )["truth_sha256"],
            "run_output_sha256": json.loads(
                (BASE / f"run-{suffix}-seal.json").read_bytes()
            )["run_output_sha256"],
        }
        for batch_id, suffix in BATCHES
    ],
    "analysis_contract": "Protocol V2 inherits V1 section 5 inference; no analysis performed in S70",
}
payload = json_bytes(expected_manifest)
if analysis.get("manifest") != expected_manifest:
    errors.append("ANALYSIS_MANIFEST")
if analysis.get("analysis_input_manifest_bytes") != len(payload):
    errors.append("ANALYSIS_BYTES")
if analysis.get("analysis_input_manifest_sha256") != sha(payload):
    errors.append("ANALYSIS_SHA")

preflight = json.loads((BASE / "run-B-preflight-import-failure.json").read_bytes())
if not (
    preflight.get("scientific_execution_started") is False
    and preflight.get("controller_process_started") is False
    and preflight.get("external_raw_output_exists") is False
    and preflight.get("run_seal_exists") is False
    and preflight.get("failure_output_exists") is False
):
    errors.append("B_PREFLIGHT_RECORD")
preflight_log = (BASE / "run-B-preflight-import-failure.log").read_text(
    encoding="utf-8", errors="replace"
)
if "ImportError" not in preflight_log or "lab002_s70_v2" not in preflight_log:
    errors.append("B_PREFLIGHT_LOG")

if (BASE / "run-A-failure.json").exists() or (BASE / "run-B-failure.json").exists():
    errors.append("SCIENTIFIC_FAILURE_ARTIFACT_PRESENT")

tracked = __import__("subprocess").check_output(
    ["git", "ls-files"], cwd=ROOT, text=True
).splitlines()
reveal_hits = [
    p for p in tracked
    if "reveal" in p.lower()
    and ("v2" in p.lower() or "locked" in p.lower())
]
if reveal_hits:
    errors.append("SECRET_REVEAL_ARTIFACT_ALREADY_TRACKED")

out = {
    "schema_version": 1,
    "decision_id": "D-181",
    "protocol_id": "LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2",
    "condition": "A",
    "code_index": 9,
    "fly_index": 1,
    "condition_B": "NOT_MATCHED",
    "batches": summaries,
    "analysis_input_manifest_sha256": analysis.get(
        "analysis_input_manifest_sha256"
    ),
    "scientific_controller_executions": {
        "A": 1,
        "B": 1,
    },
    "B_precontroller_cli_import_failure_preserved": True,
    "B_precontroller_cli_import_failure_consumed_scientific_authority": False,
    "truth_content_read_by_this_verifier": False,
    "locked_quality_metrics_computed": False,
    "secret_reveal_artifacts_tracked": reveal_hits,
    "errors": errors,
    "verdict": "PASS" if not errors else "FAIL",
}
print(json.dumps(out, indent=2, sort_keys=True))
