from pathlib import Path
import json, subprocess

ROOT=Path(__file__).resolve().parents[4]
PLAN=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d154-s50-fly-prerun/run-plan.json").read_bytes())
FLY=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json").read_bytes())
CODE=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json").read_bytes())

EXPECTED_ORDER=["eta","decay_milli","beta","novelty_weight","theta"]
EXPECTED_GRID=[[125,250],[875,937],[750,875],[1,2],[1200,2400]]
EXPECTED_OBJECTIVE="macro_recall - 0.25*route_fraction - 0.10*min(false_requests_per_1000/1000,1)"
EXPECTED_SELECTION="Maximum exact DEVELOPMENT objective; ties select lower tuple index."

errors=[]
if PLAN.get("tuple_order")!=EXPECTED_ORDER: errors.append("TUPLE_ORDER")
if PLAN.get("grid")!=EXPECTED_GRID: errors.append("GRID")
if PLAN.get("development_evaluations")!=32: errors.append("CONFIG_COUNT")
if PLAN.get("objective")!=EXPECTED_OBJECTIVE: errors.append("OBJECTIVE")
if PLAN.get("selection_rule")!=EXPECTED_SELECTION: errors.append("SELECTION_RULE")
if FLY.get("configurations_evaluated")!=32: errors.append("RESULT_CONFIG_COUNT")
if FLY.get("winner_index")!=18: errors.append("WINNER_INDEX")
if FLY.get("dev_comparator_dispositions",{}).get("A") != {
    "condition":"A","disposition":"MATCHED","fly_index":1,"code_index":9,
    "fly_minus_code_recall_exact":[-1,7],"route_gap_exact":[41,14336]
}: errors.append("A_DISPOSITION")
if FLY.get("dev_comparator_dispositions",{}).get("B") != {
    "condition":"B","disposition":"NOT_MATCHED"
}: errors.append("B_DISPOSITION")
if CODE.get("winner_index")!=17 or CODE.get("code_pareto_frontier_indices")!=[9,10,17]:
    errors.append("FROZEN_CODE")
if FLY.get("frozen_code_winner_index")!=17 or FLY.get("frozen_code_pareto_frontier_indices")!=[9,10,17]:
    errors.append("FLY_CODE_PIN")
if FLY.get("code_recalibrated_or_rerun") is not False: errors.append("CODE_RERUN")
if FLY.get("locked_data_generated_or_inspected") is not False: errors.append("LOCKED_DATA")

scope=subprocess.check_output(
    ["git","diff","--name-only","f4289a6..2581ae2","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope: errors.append("D154_D155_SCIENTIFIC_DIFF")
code_scope=subprocess.check_output(
    ["git","diff","--name-only","ec68910..2581ae2","--",
     "src/lab002_code_s40.py","scripts/lab002_s40.py",
     "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"],
    cwd=ROOT,text=True
).strip()
if code_scope: errors.append("CODE_IMMUTABILITY")

print(json.dumps({
    "schema_version":1,
    "decision_id":"D-156",
    "tuple_order":PLAN.get("tuple_order"),
    "grid":PLAN.get("grid"),
    "objective":PLAN.get("objective"),
    "selection_rule":PLAN.get("selection_rule"),
    "d154_to_d155_src_scripts_tests_data_diff":scope,
    "frozen_code_artifact_source_diff_since_d150":code_scope,
    "winner_index":FLY.get("winner_index"),
    "A":FLY.get("dev_comparator_dispositions",{}).get("A"),
    "B":FLY.get("dev_comparator_dispositions",{}).get("B"),
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
},indent=2,sort_keys=True))
