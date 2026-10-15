from pathlib import Path
import json, subprocess

ROOT=Path(__file__).resolve().parents[4]
PLAN=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d149-s40-code-prerun/run-plan.json").read_bytes())
RESULT=json.loads((ROOT/"experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json").read_bytes())

EXPECTED_ORDER=["alpha","kappa","lambda_milli","repeat_weight","theta"]
EXPECTED_GRID=[[125,250],[64,128],[750,875],[16,32],[1024,2048]]
EXPECTED_OBJECTIVE="macro_recall - 0.25*route_fraction - 0.10*min(false_requests_per_1000/1000,1)"
EXPECTED_SELECTION="Maximum exact DEVELOPMENT objective; ties select lower tuple index."
EXPECTED_PARETO="Code point X dominates Y iff recall_X>=recall_Y and route_fraction_X<=route_fraction_Y with at least one strict; exact metric ties retain lower index."

errors=[]
if PLAN.get("tuple_order")!=EXPECTED_ORDER: errors.append("TUPLE_ORDER")
if PLAN.get("grid")!=EXPECTED_GRID: errors.append("GRID")
if PLAN.get("development_evaluations")!=32: errors.append("CONFIG_COUNT")
if PLAN.get("objective")!=EXPECTED_OBJECTIVE: errors.append("OBJECTIVE")
if PLAN.get("selection_rule")!=EXPECTED_SELECTION: errors.append("SELECTION_RULE")
if PLAN.get("pareto_rule")!=EXPECTED_PARETO: errors.append("PARETO_RULE")
if RESULT.get("configurations_evaluated")!=32: errors.append("RESULT_CONFIG_COUNT")
if RESULT.get("winner_index")!=17: errors.append("WINNER_INDEX")
if RESULT.get("code_pareto_frontier_indices")!=[9,10,17]: errors.append("FRONTIER")
if RESULT.get("fly_evaluated") is not False: errors.append("FLY_SCOPE")
if RESULT.get("locked_data_generated_or_inspected") is not False: errors.append("LOCKED_SCOPE")
scope=subprocess.check_output(
    ["git","diff","--name-only","a285a5c..ec68910","--","src","scripts","tests","data"],
    cwd=ROOT,text=True
).strip()
if scope: errors.append("SCIENTIFIC_SCOPE_DIFF")
print(json.dumps({
    "schema_version":1,
    "decision_id":"D-151",
    "tuple_order":PLAN.get("tuple_order"),
    "grid":PLAN.get("grid"),
    "objective":PLAN.get("objective"),
    "selection_rule":PLAN.get("selection_rule"),
    "pareto_rule":PLAN.get("pareto_rule"),
    "d149_to_d150_src_scripts_tests_data_diff":scope,
    "errors":errors,
    "verdict":"PASS" if not errors else "FAIL",
},indent=2,sort_keys=True))
