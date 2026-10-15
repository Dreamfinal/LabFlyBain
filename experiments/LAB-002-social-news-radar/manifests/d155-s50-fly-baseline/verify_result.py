from pathlib import Path
from fractions import Fraction
import hashlib, itertools, json, re, subprocess

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d154-s50-fly-prerun/run-plan.json"
RESULT = BASE / "fly32-dev-result.json"
STDOUT = BASE / "run-stdout.json"
STDERR = BASE / "run-stderr.log"
CODE = ROOT / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def frac(pair):
    return Fraction(pair[0], pair[1])

plan = json.loads(PLAN.read_bytes())
raw = RESULT.read_bytes()
x = json.loads(raw)
code_raw = CODE.read_bytes()
code = json.loads(code_raw)
errors = []

if x.get("schema_version") != 1 or x.get("phase") != "S50 / FLY_READY" or x.get("policy") != "Fly-inspired-32":
    errors.append("RESULT_HEADER")
if x.get("implementation_commit") != plan["implementation_commit"]:
    errors.append("IMPLEMENTATION_COMMIT")
expected_exec = subprocess.check_output(
    ["git","log","-1","--format=%H","--",str(PLAN.relative_to(ROOT))],
    cwd=ROOT,text=True,
).strip()
if x.get("execution_commit") != expected_exec:
    errors.append("EXECUTION_COMMIT")
if sha(code_raw) != plan["frozen_code_result"]["sha256"]:
    errors.append("CODE_RESULT_PIN")
if x.get("frozen_code_result_sha256") != plan["frozen_code_result"]["sha256"]:
    errors.append("RESULT_CODE_PIN")
if x.get("frozen_code_winner_index") != 17 or x.get("frozen_code_pareto_frontier_indices") != [9,10,17]:
    errors.append("FROZEN_CODE_CONTENT")

for suffix,key in (
    ("contestant/observations.jsonl","development_observations_sha256"),
    ("evaluator/truth-sidecar.jsonl","development_truth_sha256"),
):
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
winner = max(range(32), key=lambda i: (objectives[i], -i))
ties = [i for i,v in enumerate(objectives) if v == objectives[winner]]
if winner != x.get("winner_index"):
    errors.append("WINNER")
if rows and rows[winner]["tuple"] != x.get("winner_tuple"):
    errors.append("WINNER_TUPLE")
# Independently recompute the Protocol V1 global Code veto and A/B matching.
code_rows = code["configurations"]
frontier = code["code_pareto_frontier_indices"]
survivors = []
per_fly = []
for fi, fly in enumerate(rows):
    fr, fq = frac(fly["macro_recall_fraction"]), frac(fly["route_fraction_exact"])
    dominators = []
    for ci, crow in enumerate(code_rows):
        cr, cq = frac(crow["macro_recall_fraction"]), frac(crow["route_fraction_exact"])
        if cr >= fr and cq <= fq:
            dominators.append(ci)
    per_fly.append({
        "fly_index": fi,
        "code_dominator_indices": dominators,
        "competitive": not bool(dominators),
    })
    if not dominators:
        survivors.append(fi)

def condition_a():
    if not survivors:
        return {"condition":"A","disposition":"NOT_COMPETITIVE"}
    pairs=[]
    for fi in survivors:
        fly=rows[fi]
        fr,fq=frac(fly["macro_recall_fraction"]),frac(fly["route_fraction_exact"])
        eligible=[]
        for ci in frontier:
            crow=code_rows[ci]
            cr,cq=frac(crow["macro_recall_fraction"]),frac(crow["route_fraction_exact"])
            gap=abs(cq-fq)
            if gap <= Fraction(1,200):
                eligible.append((ci,cr,cq,gap))
        if not eligible:
            continue
        ci,cr,cq,gap=min(eligible,key=lambda z:(-z[1],z[3],(z[2]+fq)/2,z[0]))
        pairs.append((fi,ci,fr-cr,gap,(cq+fq)/2))
    if not pairs:
        return {"condition":"A","disposition":"NOT_MATCHED"}
    fi,ci,delta,gap,_=min(pairs,key=lambda z:(-z[2],z[3],z[4],z[0],z[1]))
    return {
        "condition":"A","disposition":"MATCHED","fly_index":fi,"code_index":ci,
        "fly_minus_code_recall_exact":[delta.numerator,delta.denominator],
        "route_gap_exact":[gap.numerator,gap.denominator],
    }

def condition_b():
    if not survivors:
        return {"condition":"B","disposition":"NOT_COMPETITIVE"}
    pairs=[]
    for fi in survivors:
        fly=rows[fi]
        fr,fq=frac(fly["macro_recall_fraction"]),frac(fly["route_fraction_exact"])
        eligible=[]
        for ci in frontier:
            crow=code_rows[ci]
            cr,cq=frac(crow["macro_recall_fraction"]),frac(crow["route_fraction_exact"])
            gap=abs(cr-fr)
            if gap <= Fraction(1,50):
                eligible.append((ci,cr,cq,gap))
        if not eligible:
            continue
        ci,cr,cq,gap=min(eligible,key=lambda z:(z[2],z[3],(z[2]+fq)/2,z[0]))
        pairs.append((fi,ci,cq-fq,gap,(cq+fq)/2))
    if not pairs:
        return {"condition":"B","disposition":"NOT_MATCHED"}
    fi,ci,delta,gap,_=min(pairs,key=lambda z:(-z[2],z[3],z[4],z[0],z[1]))
    return {
        "condition":"B","disposition":"MATCHED","fly_index":fi,"code_index":ci,
        "code_minus_fly_route_exact":[delta.numerator,delta.denominator],
        "recall_gap_exact":[gap.numerator,gap.denominator],
    }

comparators={
    "code_frontier_indices":frontier,
    "surviving_fly_indices":survivors,
    "per_fly_competitiveness":per_fly,
    "A":condition_a(),
    "B":condition_b(),
}
if comparators != x.get("dev_comparator_dispositions"):
    errors.append("COMPARATOR_DISPOSITIONS")
det_keys=[
    "schema_version","phase","policy","implementation_commit","execution_commit",
    "development_observations_sha256","development_truth_sha256",
    "frozen_code_result_sha256","frozen_code_winner_index",
    "frozen_code_pareto_frontier_indices","configurations_evaluated",
    "episodes_per_configuration","fresh_child_runs","winner_index","winner_tuple",
    "winner_metrics","dev_comparator_dispositions","configurations",
]
det={k:x[k] for k in det_keys}
selection_sha=sha(json.dumps(det,sort_keys=True,separators=(",",":")).encode())
if selection_sha != x.get("deterministic_selection_sha256"):
    errors.append("SELECTION_HASH")

resources=x.get("resource_summaries",[])
if len(resources)!=32 or any(r.get("episodes")!=448 for r in resources):
    errors.append("RESOURCE_SHAPE")
max_cpu=max((r.get("max_process_cpu_seconds",999) for r in resources),default=999)
max_rss=max((r.get("max_peak_rss_bytes",999999999) for r in resources),default=999999999)
if max_cpu > plan["execution"]["child_cpu_hard_ceiling_seconds"]:
    errors.append("CPU_HARD_CEILING")
if max_rss > plan["execution"]["child_peak_rss_hard_ceiling_bytes"]:
    errors.append("RSS_HARD_CEILING")
if not all(r.get("all_one_core") and r.get("all_input_consumed_hash_match") for r in resources):
    errors.append("RESOURCE_INVARIANT")
if x.get("fresh_child_runs")!=14336 or x.get("configurations_evaluated")!=32 or x.get("episodes_per_configuration")!=448:
    errors.append("RUN_COUNTS")
if x.get("code_recalibrated_or_rerun") is not False or x.get("locked_data_generated_or_inspected") is not False:
    errors.append("SCOPE")
iso=x.get("isolation",{})
if iso.get("lanes")!=2 or not iso.get("no_capabilities_granted") or iso.get("tape_or_truth_files_granted") is not False:
    errors.append("ISOLATION")

for item in plan["development_files"]:
    payload=(ROOT/item["path"]).read_bytes()
    if len(payload)!=item["bytes"] or sha(payload)!=item["sha256"]:
        errors.append("POSTRUN_DEV_PIN_"+item["path"])

stderr_lines=[line for line in STDERR.read_text(encoding="utf-8").splitlines() if line.strip()]
seen=[]
pat=re.compile(r"^Fly-32 (\d{2})/31 objective=")
for line in stderr_lines:
    m=pat.match(line)
    if not m:
        errors.append("STDERR_UNEXPECTED")
        break
    seen.append(int(m.group(1)))
if seen!=list(range(32)):
    errors.append("STDERR_CONFIG_SEQUENCE")
stdout_obj=json.loads(STDOUT.read_bytes())
if (
    stdout_obj.get("winner_index")!=winner
    or stdout_obj.get("selection_sha256")!=selection_sha
    or stdout_obj.get("A")!=comparators["A"]
    or stdout_obj.get("B")!=comparators["B"]
):
    errors.append("STDOUT_SUMMARY")

tracked=subprocess.check_output(
    ["git","status","--porcelain","--untracked-files=no"],cwd=ROOT,text=True
).strip()

out={
    "schema_version":1,
    "decision_id":"D-155",
    "result_bytes":len(raw),
    "result_sha256":sha(raw),
    "execution_commit":x.get("execution_commit"),
    "implementation_commit":x.get("implementation_commit"),
    "configurations":len(rows),
    "episodes_per_configuration":x.get("episodes_per_configuration"),
    "fresh_child_runs":x.get("fresh_child_runs"),
    "recomputed_winner_index":winner,
    "objective_tie_indices":ties,
    "surviving_fly_indices":survivors,
    "recomputed_A":comparators["A"],
    "recomputed_B":comparators["B"],
    "recomputed_selection_sha256":selection_sha,
    "max_process_cpu_seconds":max_cpu,
    "cpu_hard_ceiling_seconds":plan["execution"]["child_cpu_hard_ceiling_seconds"],
    "max_peak_rss_bytes":max_rss,
    "rss_hard_ceiling_bytes":plan["execution"]["child_peak_rss_hard_ceiling_bytes"],
    "tracked_worktree_clean":tracked=="",
    "code_recalibrated_or_rerun":x.get("code_recalibrated_or_rerun"),
    "locked_data_generated_or_inspected":x.get("locked_data_generated_or_inspected"),
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
}
print(json.dumps(out,indent=2,sort_keys=True))
