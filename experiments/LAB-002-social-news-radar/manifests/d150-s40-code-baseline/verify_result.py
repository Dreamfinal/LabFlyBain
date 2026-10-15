from pathlib import Path
from fractions import Fraction
import hashlib, itertools, json, re, subprocess

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d149-s40-code-prerun/run-plan.json"
RESULT = BASE / "code32-dev-result.json"
STDOUT = BASE / "run-stdout.json"
STDERR = BASE / "run-stderr.log"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def frac(pair):
    return Fraction(pair[0], pair[1])

plan = json.loads(PLAN.read_bytes())
raw = RESULT.read_bytes()
x = json.loads(raw)
errors = []

if x.get("schema_version") != 1 or x.get("phase") != "S40 / BASELINES_READY" or x.get("policy") != "Code-32":
    errors.append("RESULT_HEADER")
if x.get("implementation_commit") != plan["implementation_commit"]:
    errors.append("IMPLEMENTATION_COMMIT")
expected_exec = subprocess.check_output(["git","log","-1","--format=%H","--",str(PLAN.relative_to(ROOT))],cwd=ROOT,text=True).strip()
if x.get("execution_commit") != expected_exec:
    errors.append("EXECUTION_COMMIT")
for suffix,key in (("contestant/observations.jsonl","development_observations_sha256"),("evaluator/truth-sidecar.jsonl","development_truth_sha256")):
    expected = next(i["sha256"] for i in plan["development_files"] if i["path"].endswith(suffix))
    if x.get(key) != expected:
        errors.append("DEV_RESULT_PIN_"+key)
rows = x.get("configurations", [])
grid = list(itertools.product(*plan["grid"]))
if len(rows) != 32 or [r.get("index") for r in rows] != list(range(32)):
    errors.append("CONFIG_INDEX_COUNT")
for i,row in enumerate(rows):
    expected_tuple = dict(zip(plan["tuple_order"], grid[i]))
    if row.get("tuple") != expected_tuple:
        errors.append(f"TUPLE_{i}")
    hashes = row.get("episode_action_sha256", [])
    if len(hashes) != 448:
        errors.append(f"ACTION_HASH_COUNT_{i}")
    else:
        try:
            combined = sha(b"".join(bytes.fromhex(h) for h in hashes))
        except Exception:
            combined = ""
        if combined != row.get("combined_episode_action_hashes_sha256"):
            errors.append(f"COMBINED_ACTION_HASH_{i}")
    if row.get("requested") != row.get("delivered",0) + row.get("denied",0):
        errors.append(f"REQUEST_CONSERVATION_{i}")
    if row.get("false_deliveries") != row.get("delivered",0) - row.get("on_time_delivered_targets",0):
        errors.append(f"FALSE_DELIVERY_CONSERVATION_{i}")
    fam = row.get("family_scores", {})
    if set(fam) != {f"F{k}" for k in range(1,8)} or any(v.get("positives") != 16 for v in fam.values()):
        errors.append(f"FAMILY_SHAPE_{i}")
        continue
    macro = Fraction(sum(v["hits"] for v in fam.values()),112)
    route = Fraction(row["delivered"],448*256)
    false_fraction = Fraction(row["false_requests"],448*256)
    obj = macro - Fraction(1,4)*route - Fraction(1,10)*min(false_fraction,Fraction(1,1))
    if [macro.numerator,macro.denominator] != row.get("macro_recall_fraction"):
        errors.append(f"MACRO_{i}")
    if [route.numerator,route.denominator] != row.get("route_fraction_exact"):
        errors.append(f"ROUTE_{i}")
    if [obj.numerator,obj.denominator] != row.get("development_objective_exact"):
        errors.append(f"OBJECTIVE_{i}")

objectives = [frac(r["development_objective_exact"]) for r in rows]
winner = max(range(32), key=lambda i: objectives[i])
ties = [i for i,v in enumerate(objectives) if v == objectives[winner]]
if winner != x.get("winner_index"):
    errors.append("WINNER")
if rows and rows[winner]["tuple"] != x.get("winner_tuple"):
    errors.append("WINNER_TUPLE")
frontier = []
for i,row in enumerate(rows):
    ri, qi = frac(row["macro_recall_fraction"]), frac(row["route_fraction_exact"])
    duplicate_lower = False
    dominated = False
    for j,other in enumerate(rows):
        if i == j:
            continue
        rj, qj = frac(other["macro_recall_fraction"]), frac(other["route_fraction_exact"])
        if rj == ri and qj == qi and j < i:
            duplicate_lower = True
            break
        if rj >= ri and qj <= qi and (rj > ri or qj < qi):
            dominated = True
            break
    if not duplicate_lower and not dominated:
        frontier.append(i)
if frontier != x.get("code_pareto_frontier_indices"):
    errors.append("FRONTIER")

det_keys = [
    "schema_version","phase","policy","implementation_commit","execution_commit",
    "development_observations_sha256","development_truth_sha256",
    "configurations_evaluated","episodes_per_configuration","fresh_child_runs",
    "winner_index","winner_tuple","winner_metrics","code_pareto_frontier_indices",
    "configurations",
]
det = {k:x[k] for k in det_keys}
selection_sha = sha(json.dumps(det,sort_keys=True,separators=(",",":")).encode())
if selection_sha != x.get("deterministic_selection_sha256"):
    errors.append("SELECTION_HASH")

resources = x.get("resource_summaries", [])
if len(resources) != 32 or any(r.get("episodes") != 448 for r in resources):
    errors.append("RESOURCE_SHAPE")
max_cpu = max((r.get("max_process_cpu_seconds",999) for r in resources), default=999)
max_rss = max((r.get("max_peak_rss_bytes",999999999) for r in resources), default=999999999)
if max_cpu > plan["execution"]["child_cpu_hard_ceiling_seconds"]:
    errors.append("CPU_HARD_CEILING")
if max_rss > plan["execution"]["child_peak_rss_hard_ceiling_bytes"]:
    errors.append("RSS_HARD_CEILING")
if not all(r.get("all_one_core") and r.get("all_input_consumed_hash_match") for r in resources):
    errors.append("RESOURCE_INVARIANT")
if x.get("fresh_child_runs") != 14336 or x.get("configurations_evaluated") != 32 or x.get("episodes_per_configuration") != 448:
    errors.append("RUN_COUNTS")
if x.get("fly_evaluated") is not False or x.get("locked_data_generated_or_inspected") is not False:
    errors.append("SCOPE")
iso = x.get("isolation",{})
if iso.get("lanes") != 2 or not iso.get("no_capabilities_granted") or iso.get("tape_or_truth_files_granted") is not False:
    errors.append("ISOLATION")
for item in plan["development_files"]:
    payload = (ROOT/item["path"]).read_bytes()
    if len(payload) != item["bytes"] or sha(payload) != item["sha256"]:
        errors.append("POSTRUN_DEV_PIN_"+item["path"])

stderr_lines = [line for line in STDERR.read_text(encoding="utf-8").splitlines() if line.strip()]
seen = []
pat = re.compile(r"^Code-32 (\d{2})/31 objective=")
for line in stderr_lines:
    m = pat.match(line)
    if not m:
        errors.append("STDERR_UNEXPECTED")
        break
    seen.append(int(m.group(1)))
if seen != list(range(32)):
    errors.append("STDERR_CONFIG_SEQUENCE")
stdout_obj = json.loads(STDOUT.read_bytes())
if stdout_obj.get("winner_index") != winner or stdout_obj.get("frontier") != frontier or stdout_obj.get("selection_sha256") != selection_sha:
    errors.append("STDOUT_SUMMARY")

tracked = subprocess.check_output(["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True).strip()

out = {
    "schema_version":1,
    "decision_id":"D-150",
    "result_bytes":len(raw),
    "result_sha256":sha(raw),
    "execution_commit":x.get("execution_commit"),
    "implementation_commit":x.get("implementation_commit"),
    "configurations":len(rows),
    "episodes_per_configuration":x.get("episodes_per_configuration"),
    "fresh_child_runs":x.get("fresh_child_runs"),
    "recomputed_winner_index":winner,
    "objective_tie_indices":ties,
    "recomputed_frontier":frontier,
    "recomputed_selection_sha256":selection_sha,
    "max_process_cpu_seconds":max_cpu,
    "cpu_hard_ceiling_seconds":plan["execution"]["child_cpu_hard_ceiling_seconds"],
    "max_peak_rss_bytes":max_rss,
    "rss_hard_ceiling_bytes":plan["execution"]["child_peak_rss_hard_ceiling_bytes"],
    "tracked_worktree_clean": tracked == "",
    "fly_evaluated":x.get("fly_evaluated"),
    "locked_data_generated_or_inspected":x.get("locked_data_generated_or_inspected"),
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
}
print(json.dumps(out,indent=2,sort_keys=True))
