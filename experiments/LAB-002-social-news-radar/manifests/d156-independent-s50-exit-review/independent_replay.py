from pathlib import Path
from fractions import Fraction
import hashlib, itertools, json, sys

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[4]
BASE = ROOT / "data/processed/lab002_s20_dev"
FLY_RESULT = ROOT / "experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json"
CODE_RESULT = ROOT / "experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json"
PLAN = ROOT / "experiments/LAB-002-social-news-radar/manifests/d154-s50-fly-prerun/run-plan.json"

OBS = (BASE / "contestant/observations.jsonl").read_bytes().splitlines()
TRUTH = [json.loads(x) for x in (BASE / "evaluator/truth-sidecar.jsonl").read_bytes().splitlines()]
F = json.loads(FLY_RESULT.read_bytes())
C = json.loads(CODE_RESULT.read_bytes())
P = json.loads(PLAN.read_bytes())
assert len(OBS) == 114688 and len(TRUTH) == 448

def clip(v, lo, hi):
    return max(lo, min(hi, v))

def run_config(index):
    eta,decay,beta,novelty,theta = list(itertools.product(*P["grid"]))[index]
    family_hits=[0]*7
    requested=delivered=denied=false_requests=false_deliveries=on_time=0
    episode_hashes=[]
    for ep in range(448):
        h=[0]*16; z=[0]*16; age=[256]*16
        actions=bytearray()
        quota_delivered=0
        first_qualifying=False
        delivered_hit=False
        target=TRUTH[ep].get("target")
        for tick in range(256):
            row=json.loads(OBS[ep*256+tick])
            counts=row["group_count"]; intens=row["group_intensity_milli"]
            best=-10**18; best_group=0
            for g in range(16):
                x=intens[g]; count=counts[g]; old_h=h[g]
                age1=min(256,age[g]+1)
                r=max(0,x-old_h)
                if count>0:
                    v=clip(250*min(count,4)+16*min(age1,47),0,1000)
                    age[g]=0
                else:
                    v=0
                    age[g]=age1
                h[g]=clip((decay*old_h)//1000+(eta*x)//1000,0,4000)
                z[g]=clip((beta*z[g])//1000+r+v,0,8191)
                score=z[g]+novelty*v
                if score>best:
                    best=score; best_group=g
            action=best_group if best>=theta else None
            actions.append(255 if action is None else action)
            if action is None:
                continue
            requested += 1
            is_delivered = quota_delivered < 8
            if is_delivered:
                quota_delivered += 1
                delivered += 1
            else:
                denied += 1
            qualifying=(
                isinstance(target,dict)
                and action==target["target_group"]
                and target["first_sufficient_tick"] <= tick <= target["deadline_tick"]
            )
            is_first=qualifying and not first_qualifying
            if qualifying and not first_qualifying:
                first_qualifying=True
            if not is_first:
                false_requests += 1
            if is_delivered and is_first:
                delivered_hit=True
                on_time += 1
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
        f"F{i+1}":{
            "positives":16,
            "hits":family_hits[i],
            "recall_fraction":[family_hits[i],16],
            "recall":family_hits[i]/16,
        } for i in range(7)
    }
    return {
        "index":index,
        "tuple":dict(zip(P["tuple_order"],list(itertools.product(*P["grid"]))[index])),
        "requested":requested,
        "delivered":delivered,
        "denied":denied,
        "on_time_delivered_targets":on_time,
        "false_requests":false_requests,
        "false_deliveries":false_deliveries,
        "macro_recall_fraction":[macro.numerator,macro.denominator],
        "route_fraction_exact":[route.numerator,route.denominator],
        "development_objective_exact":[objective.numerator,objective.denominator],
        "family_scores":family_scores,
        "episode_action_sha256":episode_hashes,
        "combined_episode_action_hashes_sha256":hashlib.sha256(
            b"".join(bytes.fromhex(hh) for hh in episode_hashes)
        ).hexdigest(),
    }
check_indices=[1,18,26]
replayed={i:run_config(i) for i in check_indices}
errors=[]
compare_keys=[
    "tuple","requested","delivered","denied","on_time_delivered_targets",
    "false_requests","false_deliveries","macro_recall_fraction",
    "route_fraction_exact","development_objective_exact","family_scores",
    "episode_action_sha256","combined_episode_action_hashes_sha256",
]
for i in check_indices:
    stored=F["configurations"][i]
    fresh=replayed[i]
    for key in compare_keys:
        if fresh[key] != stored[key]:
            errors.append(f"REPLAY_{i}_{key}")

# Global winner/tie from all stored exact Fly metrics.
objectives=[Fraction(*row["development_objective_exact"]) for row in F["configurations"]]
winner=max(range(32),key=lambda i:(objectives[i],-i))
tie_indices=[i for i,v in enumerate(objectives) if v==objectives[winner]]
if winner!=F["winner_index"]:
    errors.append("GLOBAL_WINNER")

# Independent complete Code weak-dominance veto.
code_rows=C["configurations"]
fly_rows=F["configurations"]
frontier=C["code_pareto_frontier_indices"]
survivors=[]
per_fly=[]
for fi,fly in enumerate(fly_rows):
    fr=Fraction(*fly["macro_recall_fraction"])
    fq=Fraction(*fly["route_fraction_exact"])
    dominators=[]
    for ci,crow in enumerate(code_rows):
        cr=Fraction(*crow["macro_recall_fraction"])
        cq=Fraction(*crow["route_fraction_exact"])
        if cr>=fr and cq<=fq:
            dominators.append(ci)
    per_fly.append({
        "fly_index":fi,
        "code_dominator_indices":dominators,
        "competitive":not bool(dominators),
    })
    if not dominators:
        survivors.append(fi)

def condition_a():
    if not survivors:
        return {"condition":"A","disposition":"NOT_COMPETITIVE"}
    pairs=[]
    for fi in survivors:
        fly=fly_rows[fi]
        fr=Fraction(*fly["macro_recall_fraction"])
        fq=Fraction(*fly["route_fraction_exact"])
        eligible=[]
        for ci in frontier:
            crow=code_rows[ci]
            cr=Fraction(*crow["macro_recall_fraction"])
            cq=Fraction(*crow["route_fraction_exact"])
            gap=abs(cq-fq)
            if gap<=Fraction(1,200):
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
        fly=fly_rows[fi]
        fr=Fraction(*fly["macro_recall_fraction"])
        fq=Fraction(*fly["route_fraction_exact"])
        eligible=[]
        for ci in frontier:
            crow=code_rows[ci]
            cr=Fraction(*crow["macro_recall_fraction"])
            cq=Fraction(*crow["route_fraction_exact"])
            gap=abs(cr-fr)
            if gap<=Fraction(1,50):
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
if comparators!=F["dev_comparator_dispositions"]:
    errors.append("COMPARATOR_DISPOSITIONS")
result={
    "schema_version":1,
    "decision_id":"D-156",
    "reviewed_root":str(ROOT),
    "reviewed_result_sha256":hashlib.sha256(FLY_RESULT.read_bytes()).hexdigest(),
    "replayed_indices":check_indices,
    "replayed_ticks":len(check_indices)*448*256,
    "replay_errors":errors,
    "recomputed_winner_index":winner,
    "objective_tie_indices":tie_indices,
    "surviving_fly_indices":survivors,
    "recomputed_A":comparators["A"],
    "recomputed_B":comparators["B"],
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
