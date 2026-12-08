"""TIC-REG-01 candidate: deterministic rank fusion and residual gain scheduling.
Synthetic research only. No evaluator labels or real-corpus authorization.
"""
import math
from contextbench_tension import profile as tension
from contextbench_coherence import profile as coherence
from contextbench_phase import robust_window
from contextbench_embedding_calibration import serialize

def relevance(docs,rankings):
    if not rankings:raise ValueError("no rankings")
    n=len(docs);out={p:0. for p in sorted(docs)}
    for r in rankings:
        if len(r)!=n or set(r)!=set(docs):raise ValueError("ranking coverage")
        for i,p in enumerate(r):out[p]+=(1. if n==1 else (n-1-i)/(n-1))/len(rankings)
    return out

def diagnostics(query,docs,s,deps,version,versions,required):
    t=tension(query,docs,s,required)
    c=coherence(docs,s,deps,version,versions)
    x=t["information"];v=c["structural"]
    return {"x":x["value"],"x_status":x["status"],"c":1-v["value"] if v["status"]=="Known" else None,
            "c_status":v["status"],"contract":t["contract"]["status"],"version":c["version"]["status"]}

def acquisition_score(r,before,after,delta,budget,beta,gamma,penalty,mode):
    if mode not in ("rank","fixed","adaptive"):raise ValueError("invalid mode")
    if any(not math.isfinite(v) or v<0 for v in (beta,gamma,penalty)) or budget<=0:raise ValueError("invalid coefficients/budget")
    if not math.isfinite(r) or not 0<=r<=1:raise ValueError("invalid relevance")
    result=r-penalty*delta/budget
    if mode=="rank":return result,"rank"
    needed=[key for key,w in (("x",beta),("c",gamma)) if w>0]
    if any(o[key+"_status"]!="Known" for o in (before,after) for key in needed):
        return result,"fallback"
    for key,w in (("x",beta),("c",gamma)):
        if w==0:continue
        a,b=before[key],after[key]
        if not all(math.isfinite(v) and 0<=v<=1 for v in (a,b)):raise ValueError("invalid residual")
        result+=w*(a if mode=="adaptive" else 1)*(a-b)
    return result,mode

def regulate(query,docs,rankings,deps,version,versions,required,tokenizer,max_files,max_tokens,
             *,seed=(),mode="adaptive",beta=1.,gamma=1.,penalty=0.,horizon=20,
             cycle=None,windows=None,start_tick=0,stop_threshold=None):
    if any(type(v) is not int or v<0 for v in (max_files,max_tokens,horizon)):raise ValueError("invalid cap")
    if mode not in ("rank","fixed","adaptive"):raise ValueError("invalid mode")
    if any(not math.isfinite(v) or v<0 for v in (beta,gamma,penalty)):raise ValueError("invalid coefficients")
    if stop_threshold is not None and (not math.isfinite(stop_threshold) or not 0<=stop_threshold<=1):raise ValueError("invalid stop")
    if not isinstance(version,str) or not version:raise ValueError("invalid version")
    if type(start_tick) is not int:raise ValueError("invalid tick")
    if not (set(seed)|set(required))<=set(docs):raise ValueError("invalid initial paths")
    if cycle is None and windows is not None:raise ValueError("cycle required")
    if cycle is not None and (windows is None or set(windows)!=set(docs)):raise ValueError("window coverage")
    if cycle is not None:
        for w in windows.values():robust_window(cycle,[],w)
    r=relevance(docs,rankings)
    def cost(s):return len(tokenizer.encode(serialize(s,docs),add_special_tokens=False,truncation=False))
    def available(p,t):return cycle is None or robust_window(cycle,[cycle.observe(t)["phase"]],windows[p])=="PASS"
    def obs(s):return diagnostics(query,docs,s,deps,version,versions,required)
    selected=sorted(set(seed)|set(required));trace=[];evaluations=0
    def fail(status,reason):return {"status":status,"reason":reason,"paths":[],"tokens":None,"trace":[],"candidate_evaluations":0}
    def finish(reason):return {"status":"Stopped","reason":reason,"paths":selected.copy(),"tokens":cost(selected),"trace":trace,"candidate_evaluations":evaluations}
    if max_tokens==0 or cost([])>max_tokens or len(selected)>max_files or cost(selected)>max_tokens:return fail("Infeasible","initial_budget")
    a=obs(selected)
    if a["contract"]!="PASS" or a["version"] not in ("PASS","NA"):return fail("Blocked","initial_guard")
    if any(not available(p,start_tick) for p in selected):return fail("Blocked","initial_window")
    for n in range(horizon):
        tick=start_tick+n
        if len(selected)>=max_files:return finish("file_cap")
        a=obs(selected);used=cost(selected)
        if stop_threshold is not None and a["x_status"]=="Known" and a["x"]<=stop_threshold:return finish("common_stop")
        choices=[];window_rejected=0
        for p in sorted(set(docs)-set(selected)):
            if versions.get(p)!=version:continue
            s=selected+[p];new_cost=cost(s)
            if new_cost>max_tokens:continue
            if not available(p,tick):window_rejected+=1;continue
            b=obs(s)
            if b["contract"]!="PASS" or b["version"]!="PASS":continue
            v,kind=acquisition_score(r[p],a,b,new_cost-used,max_tokens,beta,gamma,penalty,mode)
            evaluations+=1
            choices.append((-v,p,kind,b,new_cost))
        if not choices:
            if cycle is not None and window_rejected:
                trace.append({"tick":tick,"action":"wait","tokens":used});continue
            return finish("no_admissible_candidate")
        neg,p,kind,b,new_cost=min(choices,key=lambda row:(row[0],row[1]))
        selected.append(p)
        trace.append({"tick":tick,"action":"acquire","path":p,"score":-neg,"score_mode":kind,
                      "before":a,"after":b,"tokens":new_cost,"phase_status":"Known" if cycle else "NA"})
    return finish("horizon")
