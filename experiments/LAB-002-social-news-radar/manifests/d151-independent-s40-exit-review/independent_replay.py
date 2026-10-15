from pathlib import Path
from fractions import Fraction
import hashlib, itertools, json, sys

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
BASE = ROOT / "data/processed/lab002_s20_dev"
RESULT = ROOT / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d149-s40-code-prerun/run-plan.json"
OBS = (BASE / "contestant/observations.jsonl").read_bytes().splitlines()
TRUTH = [json.loads(x) for x in (BASE / "evaluator/truth-sidecar.jsonl").read_bytes().splitlines()]
R = json.loads(RESULT.read_bytes())
P = json.loads(PLAN.read_bytes())
assert len(OBS) == 114688 and len(TRUTH) == 448

def clip(v, lo, hi):
    return max(lo, min(hi, v))

def run_config(index):
    alpha,kappa,lam,repeat_weight,theta = list(itertools.product(*P["grid"]))[index]
    family_hits = [0]*7
    requested=delivered=denied=false_requests=false_deliveries=on_time=0
    episode_hashes=[]
    for ep in range(448):
        m=[0]*16; c=[0]*16; a=[0]*16; d=[0]*16; prior=0
        actions=bytearray()
        quota_delivered=0
        first_qualifying=False
        delivered_hit=False
        target=TRUTH[ep].get("target")
        for tick in range(256):
            row=json.loads(OBS[ep*256+tick])
            counts=row["group_count"]; intens=row["group_intensity_milli"]
            best=-10**18; best_group=0; next_nonzero=0
            for g in range(16):
                x=intens[g]; count=counts[g]; old=m[g]
                m[g]=clip(old+(alpha*(x-old))//1000,0,4000)
                u=max(0,abs(x-old)-kappa)
                c[g]=clip(max(0,c[g]+u-kappa),0,4095)
                a[g]=clip((lam*a[g])//1000+u+c[g],0,8191)
                repeat=count if (prior & (1<<g)) else 0
                d[g]=clip((7*d[g])//8+repeat,0,255)
                score=a[g]+c[g]//2-repeat_weight*d[g]
                if score>best:
                    best=score; best_group=g
                if count>0:
                    next_nonzero |= 1<<g
            prior=next_nonzero
            action=best_group if best>=theta else None
            actions.append(255 if action is None else action)
            if action is None:
                continue
            requested += 1
            is_delivered = quota_delivered < 8
            if is_delivered:
                quota_delivered += 1; delivered += 1
            else:
                denied += 1
            qualifying = (
                isinstance(target,dict)
                and action == target["target_group"]
                and target["first_sufficient_tick"] <= tick <= target["deadline_tick"]
            )
            is_first = qualifying and not first_qualifying
            if qualifying and not first_qualifying:
                first_qualifying=True
            if not is_first:
                false_requests += 1
            if is_delivered and is_first:
                delivered_hit=True; on_time += 1
            elif is_delivered:
                false_deliveries += 1
        episode_hashes.append(hashlib.sha256(actions).hexdigest())
        if delivered_hit:
            family_hits[TRUTH[ep]["family_index"]] += 1
    macro=Fraction(sum(family_hits),112)
    route=Fraction(delivered,448*256)
    falsef=Fraction(false_requests,448*256)
    objective=macro-Fraction(1,4)*route-Fraction(1,10)*min(falsef,Fraction(1,1))
    family_scores={
        f"F{i+1}":{"positives":16,"hits":family_hits[i],
                   "recall_fraction":[family_hits[i],16],
                   "recall":family_hits[i]/16}
        for i in range(7)
    }
    return {
        "index":index,
        "tuple":dict(zip(P["tuple_order"],list(itertools.product(*P["grid"]))[index])),
        "requested":requested,"delivered":delivered,"denied":denied,
        "on_time_delivered_targets":on_time,
        "false_requests":false_requests,"false_deliveries":false_deliveries,
        "macro_recall_fraction":[macro.numerator,macro.denominator],
        "route_fraction_exact":[route.numerator,route.denominator],
        "development_objective_exact":[objective.numerator,objective.denominator],
        "family_scores":family_scores,
        "episode_action_sha256":episode_hashes,
        "combined_episode_action_hashes_sha256":hashlib.sha256(
            b"".join(bytes.fromhex(h) for h in episode_hashes)
        ).hexdigest(),
    }

check_indices=[9,10,17,19]
replayed={i:run_config(i) for i in check_indices}
errors=[]
compare_keys=[
    "tuple","requested","delivered","denied","on_time_delivered_targets",
    "false_requests","false_deliveries","macro_recall_fraction",
    "route_fraction_exact","development_objective_exact","family_scores",
    "episode_action_sha256","combined_episode_action_hashes_sha256",
]
for i in check_indices:
    stored=R["configurations"][i]; fresh=replayed[i]
    for key in compare_keys:
        if fresh[key] != stored[key]:
            errors.append(f"REPLAY_{i}_{key}")

# Recompute global winner/frontier independently from stored exact metrics.
objectives=[Fraction(*row["development_objective_exact"]) for row in R["configurations"]]
recomputed_winner=max(range(32), key=lambda i:(objectives[i],-i))
tie_indices=[i for i,v in enumerate(objectives) if v==objectives[recomputed_winner]]
frontier=[]
for i,row in enumerate(R["configurations"]):
    ri=Fraction(*row["macro_recall_fraction"])
    qi=Fraction(*row["route_fraction_exact"])
    duplicate_lower=False
    dominated=False
    for j,other in enumerate(R["configurations"]):
        if i==j:
            continue
        rj=Fraction(*other["macro_recall_fraction"])
        qj=Fraction(*other["route_fraction_exact"])
        if rj==ri and qj==qi and j<i:
            duplicate_lower=True
            break
        if rj>=ri and qj<=qi and (rj>ri or qj<qi):
            dominated=True
            break
    if not duplicate_lower and not dominated:
        frontier.append(i)
if recomputed_winner != R["winner_index"]:
    errors.append("GLOBAL_WINNER")
if frontier != R["code_pareto_frontier_indices"]:
    errors.append("GLOBAL_FRONTIER")

result={
    "schema_version":1,
    "decision_id":"D-151",
    "reviewed_root":str(ROOT),
    "reviewed_result_sha256":hashlib.sha256(RESULT.read_bytes()).hexdigest(),
    "replayed_indices":check_indices,
    "replayed_ticks":len(check_indices)*448*256,
    "replay_errors":errors,
    "recomputed_winner_index":recomputed_winner,
    "objective_tie_indices":tie_indices,
    "recomputed_frontier":frontier,
    "key_config_replay":{
        str(i):{
            "tuple":replayed[i]["tuple"],
            "macro_recall_fraction":replayed[i]["macro_recall_fraction"],
            "route_fraction_exact":replayed[i]["route_fraction_exact"],
            "development_objective_exact":replayed[i]["development_objective_exact"],
            "combined_episode_action_hashes_sha256":replayed[i]["combined_episode_action_hashes_sha256"],
        } for i in check_indices
    },
    "verdict":"PASS" if not errors else "FAIL",
}
print(json.dumps(result,indent=2,sort_keys=True))
