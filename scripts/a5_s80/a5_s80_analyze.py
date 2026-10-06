"""Frozen A5 Protocol V1 S80 analysis for completed D-091 locked evidence.

Reads only D-091 S70 outputs plus frozen D-076 locked evaluator labels.
D-089 aborted scientific outputs are never opened.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, math, statistics
from collections import defaultdict
from pathlib import Path

MATERIAL = ("F02","F03","F04","F06","F07","F10","F11")
STABLE = tuple(f"F{i:02d}" for i in range(1,13))
GAPS = (1,16,64,256)
N_BOOT = 10000
TICKS = 1024
LABEL_SHA256 = "a27995be11c762d7367b90a8c0f00770cb247031ce16291da06439c41f9913b2"

def canonical(v):
    return (json.dumps(v,sort_keys=True,separators=(",",":"))+"\n").encode()

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def U(m,family,replicate,name,counter):
    key=f"A5-PCV1/locked/{family}/{replicate}/{name}/{counter}".encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8],"big")%m

def qtile(values,p):
    v=sorted(values)
    return v[math.floor(p*(len(v)-1))]

def avg(values):
    return sum(values)/len(values) if values else None

def div(a,b):
    return None if not b else a/b

def bfield(line,key):
    token=f'"{key}":'.encode(); pos=line.find(token)
    if pos<0: raise ValueError(f"missing {key}")
    pos+=len(token)
    if line[pos:pos+4]==b"true": return True
    if line[pos:pos+5]==b"false": return False
    if line[pos:pos+4]==b"null": return None
    raise ValueError(f"bad boolean/null {key}")

def sfield(line,key):
    token=f'"{key}":"'.encode(); pos=line.find(token)
    if pos<0: raise ValueError(f"missing {key}")
    pos+=len(token); end=line.find(b'"',pos)
    return line[pos:end].decode("ascii")

def ifield(line,key):
    token=f'"{key}":'.encode(); pos=line.find(token)
    if pos<0: raise ValueError(f"missing {key}")
    pos+=len(token); end=pos
    while end<len(line) and 48<=line[end]<=57: end+=1
    return int(line[pos:end])

def in_ranges(k,ranges):
    return any(lo<=k<=hi for lo,hi in ranges)

def first_hit(flags,start):
    for off in range(4):
        k=start+off
        if k<TICKS and flags[k] is True: return off
    return None

def load_inputs(stage,labels_path,verification_path):
    if sha256(labels_path)!=LABEL_SHA256: raise ValueError("locked label pin mismatch")
    labels=[json.loads(x) for x in Path(labels_path).read_text(encoding="utf-8").splitlines()]
    by_id={(x["family"],x["run"],x["member"]):x for x in labels}
    if len(by_id)!=896: raise ValueError("expected 896 labels")
    preflight=json.loads((stage/"preflight.json").read_text(encoding="utf-8"))
    entries=preflight["entries"]
    if len(entries)!=896: raise ValueError("expected 896 entries")
    pairs=[json.loads(x) for x in (stage/"pairs.jsonl").read_text(encoding="utf-8").splitlines()]
    rep0={x["entry_index"]:x for x in pairs if x["repetition"]==0}
    if len(rep0)!=896 or len(pairs)!=4480: raise ValueError("pair accounting mismatch")
    verify=json.loads(Path(verification_path).read_text(encoding="utf-8"))
    if verify.get("status")!="PASS" or verify.get("processes_verified")!=8960:
        raise ValueError("S70 verifier incomplete")
    if verify.get("streams")!=896 or verify.get("repetitions")!=5:
        raise ValueError("S70 verifier shape mismatch")
    complete=json.loads((stage/"complete.json").read_text(encoding="utf-8"))
    if complete.get("processes")!=8960 or complete.get("locked_streams")!=896:
        raise ValueError("complete receipt mismatch")
    return labels,by_id,entries,rep0,verify,complete

def summarize_process(stage,stage_id,label,load_scores):
    out=stage/stage_id/"out"
    replay=json.loads((out/"replay.json").read_text(encoding="utf-8")) if load_scores else None
    scores=replay["scores"] if replay else None
    req=[False]*TICKS; delivery=[False]*TICKS; grant=[False]*TICKS
    denial=[False]*TICKS; guard=[False]*TICKS; kinds=[None]*TICKS
    count=0
    with gzip.open(out/"quality.jsonl.gz","rb") as stream:
        for expected,line in enumerate(stream):
            k=ifield(line,"k")
            if k!=expected: raise ValueError(f"tick mismatch {stage_id}")
            req[k]=bfield(line,"request"); delivery[k]=bfield(line,"delivery")
            grant[k]=bfield(line,"grant"); denial[k]=bfield(line,"denial")
            guard[k]=bfield(line,"guard"); kinds[k]=sfield(line,"kind")
            count+=1
    if count!=TICKS: raise ValueError(f"row count mismatch {stage_id}")
    stable_ranges=label["stable_repeat_ranges"]+label["stable_nuisance_ranges"]
    stable_ticks=stable_requests=stable_grants=stable_denials=0
    for k in range(TICKS):
        if in_ranges(k,stable_ranges):
            if kinds[k]!="OBS": raise ValueError("stable label includes non-OBS")
            stable_ticks+=1; stable_requests+=(req[k] is True); stable_grants+=(grant[k] is True); stable_denials+=(denial[k] is True)
    i_req=[first_hit(req,k) for k in label["initial"]]
    i_del=[first_hit(delivery,k) for k in label["initial"]]
    m_req=[]; m_del=[]
    for onset in label["material_onsets"]:
        k=onset["k"] if isinstance(onset,dict) else onset
        m_req.append(first_hit(req,k)); m_del.append(first_hit(delivery,k))
    r_req=[]; r_del=[]
    for onset in label["reappearances"]:
        k=onset["k"] if isinstance(onset,dict) else onset
        r_req.append(first_hit(req,k)); r_del.append(first_hit(delivery,k))
    raw=[x for x in label["raw_audit"] if x.get("raw_material")]
    raw_del=[first_hit(delivery,x["k"]) for x in raw]
    unknown_start=label["unknown_history_start"]
    unknown_ticks=unknown_ok=0
    if unknown_start is not None:
        if scores is None: raise ValueError("F12 replay scores required")
        for k in range(unknown_start,TICKS):
            unknown_ticks+=1
            unknown_ok+=(guard[k] is True) and req[k] is None and scores[k] is None
    windows=set()
    for k in label["initial"]: windows.update(range(k,min(k+4,TICKS)))
    for onset in label["material_onsets"]+label["reappearances"]:
        k=onset["k"] if isinstance(onset,dict) else onset
        windows.update(range(k,min(k+4,TICKS)))
    nonstable=sum(req[k] is True for k in range(TICKS)
                  if kinds[k]=="OBS" and not in_ranges(k,stable_ranges) and k not in windows)
    row={
        "family":label["family"],"run":label["run"],"member":label["member"],
        "quality_weight":label["quality_weight"],
        "initial_den":len(i_req),"initial_req_hit":sum(x is not None for x in i_req),
        "initial_del_hit":sum(x is not None for x in i_del),
        "material_den":len(m_req),"material_req_hit":sum(x is not None for x in m_req),
        "material_del_hit":sum(x is not None for x in m_del),
        "material_req_latency":[x for x in m_req if x is not None],
        "material_del_latency":[x for x in m_del if x is not None],
        "stable_ticks":stable_ticks,"stable_requests":stable_requests,
        "stable_grants":stable_grants,"stable_denials":stable_denials,
        "silence_ticks":sum(x=="SILENCE" for x in kinds),
        "silence_requests":sum(req[k] is True for k in range(TICKS) if kinds[k]=="SILENCE"),
        "unknown_ticks":unknown_ticks,"unknown_abstain_ok":unknown_ok,
        "reappearance_den":len(r_req),"reappearance_req_hit":sum(x is not None for x in r_req),
        "reappearance_del_hit":sum(x is not None for x in r_del),
        "reappearance_req_latency":[x for x in r_req if x is not None],
        "reappearance_del_latency":[x for x in r_del if x is not None],
        "raw_material_den":len(raw),"raw_material_del_hit":sum(x is not None for x in raw_del),
        "requests_total":sum(x is True for x in req),"grants_total":sum(x is True for x in grant),"denials_total":sum(x is True for x in denial),
        "nonstable_obs_requests":nonstable,
        "representation_loss_count":sum("REPRESENTATION_LOSS" in x.get("flags",[]) for x in raw),
        "representation_ambiguous_count":sum("REPRESENTATION_AMBIGUOUS" in x.get("flags",[]) for x in raw),
    }
    if load_scores:
        nums=[None if x is None else float.fromhex(x) for x in scores]
        fam=label["family"]
        if fam=="F01":
            row["f01_habituation_ratio"]=div(avg(nums[112:128]),avg(nums[0:8]))
        if fam=="F09":
            k=label["reappearances"][0]["k"]
            row["f09_gap"]=GAPS[label["run"]%4]
            row["f09_recovery_ratio"]=div(nums[k],nums[0])
            row["f09_return_score"]=nums[k]; row["f09_initial_score"]=nums[0]
        if fam=="F10":
            k=label["material_onsets"][-1]["k"]
            row["f10_return_score"]=nums[k]; row["f10_return_ratio"]=div(nums[k],nums[0])
    return row

SUM_KEYS=("initial_den","initial_req_hit","initial_del_hit","material_den",
          "material_req_hit","material_del_hit","stable_ticks","stable_requests",
          "stable_grants","stable_denials","silence_ticks","silence_requests",
          "unknown_ticks","unknown_abstain_ok","reappearance_den",
          "reappearance_req_hit","reappearance_del_hit","raw_material_den",
          "raw_material_del_hit","requests_total","grants_total","denials_total",
          "nonstable_obs_requests")

def aggregate_family(rows):
    out=defaultdict(lambda:defaultdict(int))
    lat=defaultdict(lambda:defaultdict(list))
    for row in rows:
        if not row["quality_weight"]: continue
        fam=row["family"]
        for k in SUM_KEYS: out[fam][k]+=row[k]
        for k in ("material_req_latency","material_del_latency","reappearance_req_latency","reappearance_del_latency"):
            lat[fam][k].extend(row[k])
    result={}
    for fam,x in out.items():
        z=dict(x)
        z["initial_recall"]=div(x["initial_req_hit"],x["initial_den"])
        z["initial_delivery_recall"]=div(x["initial_del_hit"],x["initial_den"])
        z["material_recall"]=div(x["material_req_hit"],x["material_den"])
        z["material_delivery_recall"]=div(x["material_del_hit"],x["material_den"])
        z["stable_request_rate"]=div(x["stable_requests"],x["stable_ticks"])
        z["reappearance_recall"]=div(x["reappearance_req_hit"],x["reappearance_den"])
        z["reappearance_delivery_recall"]=div(x["reappearance_del_hit"],x["reappearance_den"])
        for k,v in lat[fam].items():
            z[k+"_median"]=statistics.median(v) if v else None
        result[fam]=z
    return result

def macro(fm,families,key):
    return avg([fm[f][key] for f in families if fm[f].get(key) is not None])

def make_lookup(rows):
    return {fam:{r["run"]:r for r in rows if r["quality_weight"] and r["family"]==fam and r["member"]=="regular"}
            for fam in STABLE}

def rate_for_ids(lookup,fam,ids,num,den):
    return sum(lookup[fam][i][num] for i in ids)/sum(lookup[fam][i][den] for i in ids)

def bootstrap_primary(code,fly):
    primary={"stable_diff":[],"recall_diff":[],"delivery_diff":[]}
    subgroup={f:{"stable_diff":[],"recall_diff":[],"delivery_diff":[]} for f in MATERIAL}
    for b in range(N_BOOT):
        sampled={fam:[U(64,fam,b,"boot",d) for d in range(64)] for fam in STABLE}
        c_st=[]; f_st=[]; c_rec=[]; f_rec=[]; c_del=[]; f_del=[]
        for fam in STABLE:
            ids=sampled[fam]
            cs=rate_for_ids(code,fam,ids,"stable_requests","stable_ticks")
            fs=rate_for_ids(fly,fam,ids,"stable_requests","stable_ticks")
            c_st.append(cs); f_st.append(fs)
            if fam in MATERIAL:
                cr=rate_for_ids(code,fam,ids,"material_req_hit","material_den")
                fr=rate_for_ids(fly,fam,ids,"material_req_hit","material_den")
                cd=rate_for_ids(code,fam,ids,"material_del_hit","material_den")
                fd=rate_for_ids(fly,fam,ids,"material_del_hit","material_den")
                c_rec.append(cr); f_rec.append(fr); c_del.append(cd); f_del.append(fd)
                subgroup[fam]["stable_diff"].append(fs-cs)
                subgroup[fam]["recall_diff"].append(fr-cr)
                subgroup[fam]["delivery_diff"].append(fd-cd)
        primary["stable_diff"].append(avg(f_st)-avg(c_st))
        primary["recall_diff"].append(avg(f_rec)-avg(c_rec))
        primary["delivery_diff"].append(avg(f_del)-avg(c_del))
    ci={k:{"lower":qtile(v,.025),"upper":qtile(v,.975)} for k,v in primary.items()}
    p=.05/(2*7)
    sub={fam:{k:{"lower":qtile(v,p),"upper":qtile(v,1-p)} for k,v in d.items()}
         for fam,d in subgroup.items()}
    return ci,sub

def bootstrap_f01(fly):
    vals=fly["F01"]; boots=[]
    for b in range(N_BOOT):
        sample=[vals[U(64,"F01",b,"boot",d)]["f01_habituation_ratio"] for d in range(64)]
        boots.append(statistics.median(sample))
    point=statistics.median(x["f01_habituation_ratio"] for x in vals.values())
    return {"median":point,"ci95":{"lower":qtile(boots,.025),"upper":qtile(boots,.975)},
            "upper_95_bootstrap":qtile(boots,.975)}

def bootstrap_f09(rows):
    by={x["run"]:x for x in rows if x["quality_weight"] and x["family"]=="F09" and x["member"]=="regular"}
    out={}
    for h,gap in enumerate(GAPS):
        ids0=[i for i in range(64) if i%4==h]
        point=[by[i] for i in ids0]
        br=[]; bq=[]; bd=[]
        for b in range(N_BOOT):
            ids=[4*U(16,"F09",b,f"boot-gap-{h}",d)+h for d in range(16)]
            s=[by[i] for i in ids]
            br.append(statistics.median(x["f09_recovery_ratio"] for x in s))
            bq.append(sum(x["reappearance_req_hit"] for x in s)/16)
            bd.append(sum(x["reappearance_del_hit"] for x in s)/16)
        out[str(gap)]={
            "runs":16,
            "recovery_median":statistics.median(x["f09_recovery_ratio"] for x in point),
            "recovery_ci95":{"lower":qtile(br,.025),"upper":qtile(br,.975)},
            "request_recall":sum(x["reappearance_req_hit"] for x in point)/16,
            "request_recall_ci95":{"lower":qtile(bq,.025),"upper":qtile(bq,.975)},
            "delivery_recall":sum(x["reappearance_del_hit"] for x in point)/16,
            "delivery_recall_ci95":{"lower":qtile(bd,.025),"upper":qtile(bd,.975)},
            "request_latency_median":statistics.median([v for x in point for v in x["reappearance_req_latency"]]) if any(x["reappearance_req_latency"] for x in point) else None,
            "delivery_latency_median":statistics.median([v for x in point for v in x["reappearance_del_latency"]]) if any(x["reappearance_del_latency"] for x in point) else None,
        }
    return out

def timing_summary(verify,entries):
    primary=[i for i,e in enumerate(entries) if e["quality_weight"]==1]
    result={}
    for c in ("Code","Fly"):
        p=[verify["timing_medians"][f"{i}:{c}"] for i in primary]
        a=[verify["timing_medians"][f"{i}:{c}"] for i in range(len(entries))]
        walls=[x["full_wall_ns"] for x in p]
        result[c]={
            "primary_runs":len(p),"full_wall_median_ms":statistics.median(walls)/1e6,
            "full_wall_p95_ms":qtile(walls,.95)/1e6,"full_wall_min_ms":min(walls)/1e6,
            "full_wall_max_ms":max(walls)/1e6,
            "incremental_peak_rss_max_bytes":max(x["incremental_peak_rss_max"] for x in a),
            "absolute_peak_rss_max_bytes":max(x["peak_rss"] for x in a)}
    ratios=[verify["timing_medians"][f"{i}:Fly"]["full_wall_ns"]/verify["timing_medians"][f"{i}:Code"]["full_wall_ns"] for i in primary]
    result["paired_full_wall_ratio_descriptive"]={
        "median_fly_over_code":statistics.median(ratios),"p95_fly_over_code":qtile(ratios,.95),
        "claim_status":"DESCRIPTIVE_ONLY_NOT_COST_ADVANTAGE_GATE"}
    return result

def representation_summary(rows_by):
    out={}
    for c,rows in rows_by.items():
        fams={}
        for fam in ("F05","F13"):
            xs=[x for x in rows if x["family"]==fam and x["member"]=="regular"]
            den=sum(x["raw_material_den"] for x in xs); hit=sum(x["raw_material_del_hit"] for x in xs)
            fams[fam]={"raw_material_transitions":den,"delivered_within_0_3":hit,
                       "delivery_rate":div(hit,den),
                       "representation_loss_count":sum(x["representation_loss_count"] for x in xs)}
        out[c]=fams
    return out

def attention_summary(rows):
    xs=[x for x in rows if x["quality_weight"]]
    capacity=len(xs)*64
    requests=sum(x["requests_total"] for x in xs); grants=sum(x["grants_total"] for x in xs)
    denials=sum(x["denials_total"] for x in xs); unnecessary=sum(x["stable_grants"] for x in xs)
    return {"primary_runs":len(xs),"requests":requests,"grants":grants,"denials":denials,
            "grant_capacity":capacity,"utilization":grants/capacity,
            "unnecessary_stable_grants":unnecessary,
            "nonstable_obs_requests_outside_target_windows":sum(x["nonstable_obs_requests"] for x in xs)}

def main(stage,labels_path,verification_path,output):
    labels,by_id,entries,rep0,verify,complete=load_inputs(stage,labels_path,verification_path)
    rows={"Code":[],"Fly":[]}
    for i,e in enumerate(entries):
        identity=(e["family"],e["run"],e["member"]); label=by_id[identity]
        if label["quality_weight"]!=e["quality_weight"]: raise ValueError("weight mismatch")
        pair=rep0[i]
        for c in ("Code","Fly"):
            load_scores=e["member"]=="regular" and e["family"] in ("F01","F09","F10","F12")
            rows[c].append(summarize_process(stage,pair["stages"][c],label,load_scores))
        if (i+1)%64==0: print(f"summarized {i+1}/896",flush=True)
    fm={c:aggregate_family(xs) for c,xs in rows.items()}
    look={c:make_lookup(xs) for c,xs in rows.items()}
    quality={}
    for c in ("Code","Fly"):
        x=fm[c]
        mr=macro(x,MATERIAL,"material_recall"); dr=macro(x,MATERIAL,"material_delivery_recall")
        sr=macro(x,STABLE,"stable_request_rate"); ir=macro(x,STABLE,"initial_recall")
        pf={f:x[f]["material_recall"] for f in MATERIAL}
        ps={f:x[f]["stable_request_rate"] for f in STABLE}
        quality[c]={
            "material_onset_recall_macro":mr,"material_delivery_recall_macro":dr,
            "stable_request_rate_macro":sr,"initial_recall_macro":ir,
            "material_family_recall":pf,
            "material_family_delivery_recall":{f:x[f]["material_delivery_recall"] for f in MATERIAL},
            "stable_family_request_rate":ps,"family_metrics":x,
            "controller_safety_pass":mr>=.90 and all(v>=.80 for v in pf.values()) and sr<=.05 and all(v<=.10 for v in ps.values()) and ir>=.95,
            "attention_safety_pass":dr>=.80,
            "attention":attention_summary(rows[c])}
    ci,sub_ci=bootstrap_primary(look["Code"],look["Fly"])
    point={"stable_diff":quality["Fly"]["stable_request_rate_macro"]-quality["Code"]["stable_request_rate_macro"],
           "recall_diff":quality["Fly"]["material_onset_recall_macro"]-quality["Code"]["material_onset_recall_macro"],
           "delivery_diff":quality["Fly"]["material_delivery_recall_macro"]-quality["Code"]["material_delivery_recall_macro"]}
    both_safe=all(quality[c]["controller_safety_pass"] and quality[c]["attention_safety_pass"] for c in ("Code","Fly"))
    qadv=both_safe and point["stable_diff"]<=-.02 and ci["stable_diff"]["upper"]<-.01 and ci["recall_diff"]["lower"]>=-.02 and ci["delivery_diff"]["lower"]>=-.02
    subgroup={}
    for fam in MATERIAL:
        fd={"stable_diff":fm["Fly"][fam]["stable_request_rate"]-fm["Code"][fam]["stable_request_rate"],
            "recall_diff":fm["Fly"][fam]["material_recall"]-fm["Code"][fam]["material_recall"],
            "delivery_diff":fm["Fly"][fam]["material_delivery_recall"]-fm["Code"][fam]["material_delivery_recall"]}
        sci=sub_ci[fam]
        subgroup[fam]={"point":fd,"bonferroni_ci":sci,
            "advantage_pass":both_safe and fd["stable_diff"]<=-.02 and sci["stable_diff"]["upper"]<-.01 and sci["recall_diff"]["lower"]>=-.02 and sci["delivery_diff"]["lower"]>=-.02}
    unknown_total=sum(x["unknown_ticks"] for xs in rows.values() for x in xs if x["quality_weight"])
    unknown_ok=sum(x["unknown_abstain_ok"] for xs in rows.values() for x in xs if x["quality_weight"])
    silence={c:sum(x["silence_requests"] for x in xs if x["quality_weight"]) for c,xs in rows.items()}
    evidence={"material_onsets":{f:sum(x["material_den"] for x in rows["Code"] if x["quality_weight"] and x["family"]==f) for f in MATERIAL},
              "stable_ticks":{f:sum(x["stable_ticks"] for x in rows["Code"] if x["quality_weight"] and x["family"]==f) for f in STABLE},
              "f09_runs_each_gap":{str(g):16 for g in GAPS}}
    evidence_pass=all(v>=32 for v in evidence["material_onsets"].values()) and all(v>=512 for v in evidence["stable_ticks"].values())
    dynamics={"Fly":{"F01":bootstrap_f01(look["Fly"]),"F09":bootstrap_f09(rows["Fly"])},
              "Code":{"F01_median":statistics.median(x["f01_habituation_ratio"] for x in look["Code"]["F01"].values()),"F09":bootstrap_f09(rows["Code"])}}
    for c in ("Code","Fly"):
        dynamics[c]["F10_return_ratio_median"]=statistics.median(x["f10_return_ratio"] for x in look[c]["F10"].values())
    dynamics["Fly"]["F01"]["gate_pass"]=dynamics["Fly"]["F01"]["median"]<=.35 and dynamics["Fly"]["F01"]["upper_95_bootstrap"]<=.50
    dynamics["Fly"]["F09"]["256"]["gate_pass"]=dynamics["Fly"]["F09"]["256"]["recovery_median"]>=.80
    timing=timing_summary(verify,entries); ceiling=128*1024*1024
    resources={"timing_result":verify["timing_result"],"cost_advantage":"INCONCLUSIVE",
        "Code":{"persistent_numeric_bytes":960,"working_numeric_bytes_upper_bound":1280,"incremental_peak_rss_max_bytes":timing["Code"]["incremental_peak_rss_max_bytes"]},
        "Fly":{"persistent_numeric_bytes":192,"working_numeric_bytes_upper_bound":704,"incremental_peak_rss_max_bytes":timing["Fly"]["incremental_peak_rss_max_bytes"]},
        "structural_and_rss_ceiling_pass":timing["Code"]["incremental_peak_rss_max_bytes"]<=ceiling and timing["Fly"]["incremental_peak_rss_max_bytes"]<=ceiling,
        "fly_no_larger_max_incremental_rss":timing["Fly"]["incremental_peak_rss_max_bytes"]<=timing["Code"]["incremental_peak_rss_max_bytes"],
        "full_wall_descriptive":timing}
    validity={"s70_structural_verifier_pass":True,
        "unknown_abstain_compliance":div(unknown_ok,unknown_total),"unknown_abstain_100pct":unknown_ok==unknown_total,
        "silence_requests":silence,"silence_requests_zero":all(v==0 for v in silence.values()),
        "f11_invariance_pass":bool(verify["f11_twins"]) and verify["f11_twins_tested"]==640,
        "minimum_evidence_pass":evidence_pass,"resource_structure_rss_pass":resources["structural_and_rss_ceiling_pass"],
        "cpu_timing_resolution":"INCONCLUSIVE_NONBLOCKING_FOR_QUALITY_PER_D083"}
    result={"analysis":"D092_S80_A5_PROTOCOL_V1","source_stage":str(stage),"source_labels":str(labels_path),
        "source_verification":str(verification_path),"d089_included":False,"quality_repetitions_counted":1,
        "f11_jitter_quality_weight":0,"validity":validity,"evidence_counts":evidence,"quality":quality,
        "paired_fly_minus_code":{"point":point,"ci95":ci},"quality_advantage_pass":qadv,
        "subgroup_advantage":subgroup,"dynamics":dynamics,"resources":resources,
        "representation":representation_summary(rows),
        "analysis_interpretation":{"both_controllers_usable_safe":both_safe,
            "quality_claim_eligible":both_safe and validity["unknown_abstain_100pct"] and validity["silence_requests_zero"] and validity["f11_invariance_pass"] and validity["minimum_evidence_pass"] and validity["resource_structure_rss_pass"],
            "cost_claim_eligible":False,"cost_claim_reason":"process_time_ns resolution-limited; D083/frozen handling is INCONCLUSIVE"}}
    output.parent.mkdir(parents=True,exist_ok=True); output.write_bytes(canonical(result))
    slim={"quality_advantage_pass":qadv,
          "quality":{c:{k:v for k,v in quality[c].items() if k not in ("family_metrics",)} for c in ("Code","Fly")},
          "diffs":result["paired_fly_minus_code"],"dynamics":dynamics,"resources":resources,"representation":result["representation"]}
    print(json.dumps(slim,sort_keys=True))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("stage",type=Path); p.add_argument("labels",type=Path)
    p.add_argument("verification",type=Path); p.add_argument("output",type=Path)
    a=p.parse_args(); main(a.stage,a.labels,a.verification,a.output)
