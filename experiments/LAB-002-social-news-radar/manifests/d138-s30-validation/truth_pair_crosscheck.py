from pathlib import Path
import json, hashlib
from collections import Counter, defaultdict

ROOT=Path(__file__).resolve().parents[4]
BASE=ROOT/"data/processed/lab002_s20_dev"
rows=[json.loads(x) for x in (BASE/"contestant/observations.jsonl").read_bytes().splitlines()]
sidecars=[json.loads(x) for x in (BASE/"evaluator/truth-sidecar.jsonl").read_bytes().splitlines()]
assert len(rows)==114688 and len(sidecars)==448

DEAD=(15,15,15,1,3,15,3)

def witness(ep,f,g):
    active=[]
    for t,row in enumerate(ep):
        x=row["group_intensity_milli"][g]; count=row["group_count"][g]
        prior=[a for a in active if a[0] < t]
        if f==0 and count and len(prior)>=3:
            vals=[v for _,v,_ in prior[-3:]]+[x]
            if all(a<b for a,b in zip(vals,vals[1:])) and vals[-1]-vals[0]>=240: return t
        elif f==1:
            win=ep[max(0,t-15):t+1]
            act=[r for r in win if r["group_count"][g]>0]
            if len(act)>=4 and sum(r["group_intensity_milli"][g]//80 for r in act)>=8: return t
        elif f==2 and count and len(prior)>=4:
            baseline=prior[-4:-1]; first=prior[-1]
            gap=first[0]-baseline[-1][0]-1
            med=sorted(v for _,v,_ in baseline)[1]
            if 32<=gap<=96 and first[1]>=med+160 and x>=med+160 and abs(first[1]-x)<=80: return t
        elif f==3 and count and x>=700 and len(prior)>=3:
            if x-sorted(v for _,v,_ in prior[-3:])[1]>=300: return t
        elif f==4 and count>=3 and 1800<=x<=2160: return t
        elif f==5 and count:
            for j in range(len(prior)-1,-1,-1):
                at,val,_=prior[j]
                idle=at-(prior[j-1][0] if j else -1)-1
                if 1<=t-at<=4 and idle>=5 and x>=400 and val>=400 and abs(x-val)<=100: return t
        elif f==6 and count>=2 and x>=1400: return t
        if count: active.append((t,x,count))
    return None

def ba(columns):
    best=(0.5,None)
    for name,pairs in columns.items():
        L=[x for x,_ in pairs]; R=[y for _,y in pairs]; vals=sorted(set(L+R)); n=len(L)
        th=[float("-inf")]+[(a+b)/2 for a,b in zip(vals,vals[1:])]+[float("inf")]
        for z in th:
            for high in (True,False):
                tp=tn=0
                for i,v in enumerate(L+R):
                    pred=v>z
                    if not high: pred=not pred
                    if i<n: tp+=int(pred)
                    else: tn+=int(not pred)
                score=(tp/n+tn/n)/2
                if score>best[0]: best=(score,name)
    return best

byaddr={}
role_counts=Counter()
truth_errors=[]
audit_errors=[]
for p,sc in enumerate(sidecars):
    ep=rows[p*256:(p+1)*256]
    f,e=sc["family_index"],sc["episode_index"]
    expected="positive" if e<16 else "paired_decoy" if e<32 else "background_negative"
    if sc["role"]!=expected: truth_errors.append([p,"role"])
    role_counts[expected]+=1
    if expected=="background_negative":
        if sc["candidate_group"] is not None or sc["start_tick"] is not None or sc["target"] is not None:
            truth_errors.append([p,"background_truth"])
        for g in range(16):
            if witness(ep,f,g) is not None: truth_errors.append([p,"background_witness",g])
    else:
        g=sc["candidate_group"]; w=witness(ep,f,g)
        if expected=="positive":
            target=sc["target"]
            if not isinstance(target,dict): truth_errors.append([p,"missing_target"])
            else:
                if target["target_group"]!=g or target["first_sufficient_tick"]!=w or target["deadline_tick"]!=(w+DEAD[f] if w is not None else None):
                    truth_errors.append([p,"positive_truth"])
                if w is None or witness(ep[:w],f,g) is not None: truth_errors.append([p,"earliest_prefix"])
        else:
            if sc["target"] is not None or w is not None: truth_errors.append([p,"decoy_truth"])
    audit=sc["audit"]
    groups=[[sum(r["group_count"][g] for r in ep),sum(r["group_intensity_milli"][g] for r in ep)] for g in range(16)]
    if audit["group_totals"]!=groups: audit_errors.append([p,"group_totals"])
    missing=sorted(r["missing_count"] for r in ep)
    if audit["sorted_missing_counts"]!=missing: audit_errors.append([p,"missing"])
    flat=[]
    multis=audit["tick_intensity_multisets"]
    if len(multis)!=256: audit_errors.append([p,"multiset_shape"])
    else:
        for t,vals in enumerate(multis):
            if vals!=sorted(vals) or len(vals)!=sum(ep[t]["group_count"]) or sum(vals)!=sum(ep[t]["group_intensity_milli"]):
                audit_errors.append([p,"multiset_wire",t]); break
            flat.extend(vals)
        if audit["sorted_intensities"]!=sorted(flat): audit_errors.append([p,"sorted_intensities"])
    byaddr[(f,e)]=(sc,ep,groups,missing,multis,sorted(flat))

pair_errors=[]
cols=defaultdict(list)
for f in range(7):
    for i in range(16):
        a=byaddr[(f,i)]; b=byaddr[(f,i+16)]
        sa,sb=a[0],b[0]
        for k in ("candidate_group","start_tick","scheduled_recipe_records","received_recipe_records","scheduled_background_records","dropped_recipe_indices","background_fingerprint"):
            if sa[k]!=sb[k]: pair_errors.append([f,i,k])
        if a[2]!=b[2]: pair_errors.append([f,i,"group_totals"])
        if a[3]!=b[3]: pair_errors.append([f,i,"sorted_missing"])
        if a[5]!=b[5]: pair_errors.append([f,i,"sorted_intensities"])
        if f in (4,6) and a[4]!=b[4]: pair_errors.append([f,i,"tick_multisets"])
        for k in ("candidate_group","start_tick","scheduled_recipe_records","received_recipe_records","scheduled_background_records"):
            cols[k].append((sa[k],sb[k]))
        cols["dropped_recipe_count"].append((len(sa["dropped_recipe_indices"]),len(sb["dropped_recipe_indices"])))
        for g,(lv,rv) in enumerate(zip(a[2],b[2])):
            cols[f"group_{g}_count"].append((lv[0],rv[0]))
            cols[f"group_{g}_sum"].append((lv[1],rv[1]))
        for j,(lv,rv) in enumerate(zip(a[5],b[5])):
            cols[f"sorted_intensity_{j}"].append((lv,rv))
        for j,(lv,rv) in enumerate(zip(a[3],b[3])):
            cols[f"sorted_missing_{j}"].append((lv,rv))
        if f in (4,6):
            for t,(lv,rv) in enumerate(zip(a[4],b[4])):
                cols[f"co_count_{t}"].append((len(lv),len(rv)))
                cols[f"co_sum_{t}"].append((sum(lv),sum(rv)))

score,column=ba(cols)
result={
 "role_counts":dict(role_counts),
 "truth_errors":len(truth_errors),
 "truth_error_examples":truth_errors[:10],
 "audit_errors":len(audit_errors),
 "audit_error_examples":audit_errors[:10],
 "pair_checks":112,
 "pair_errors":len(pair_errors),
 "pair_error_examples":pair_errors[:10],
 "nuisance_columns":len(cols),
 "max_balanced_accuracy":score,
 "max_column":column,
 "threshold":0.55,
 "verdict":"PASS" if not truth_errors and not audit_errors and not pair_errors and score<=0.55 else "FAIL"
}
print(json.dumps(result,indent=2,sort_keys=True))
