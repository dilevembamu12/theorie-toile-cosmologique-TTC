"""Bounded discrete acquisition; no real corpus admission."""
import math
from contextbench_embedding_calibration import serialize
from contextbench_coupling import assess
from contextbench_phase import robust_window

def regulate(query,docs,deps,version,versions,required,tokenizer,max_files,max_tokens,
             *,seed=(),cycle=None,start_tick=0,target=None,windows=None,k=1,horizon=20,epsilon=1e-12):
    if any(type(v) is not int or v<0 for v in (max_files,max_tokens,horizon)):raise ValueError("invalid budget")
    if not math.isfinite(k) or not 0<=k<=4 or not math.isfinite(epsilon) or epsilon<0:raise ValueError("invalid parameters")
    if not set(seed)<=set(docs) or not set(required)<=set(docs):raise ValueError("invalid initial paths")
    if cycle is None and (windows is not None or target is not None):raise ValueError("cycle required")
    if cycle is not None and (windows is None or set(windows)!=set(docs) or target is None):raise ValueError("incomplete cycle specification")
    selected=sorted(set(seed)|set(required))
    def cost(s):return len(tokenizer.encode(serialize(s,docs),add_special_tokens=False,truncation=False))
    def observe(s,t):
        return assess(query,docs,s,deps,version,versions,required,cycle=cycle,tick=t if cycle else None,target=target,k=k)
    def available(p,t):
        return cycle is None or robust_window(cycle,[cycle.observe(t)["phase"]],windows[p])=="PASS"
    trace=[]
    def finish(status,reason):
        return {"status":status,"reason":reason,"paths":selected.copy(),"tokens":cost(selected),"trace":trace}
    if len(selected)>max_files or cost(selected)>max_tokens:
        selected=[];return finish("Infeasible","initial_budget")
    if any(versions.get(p)!=version for p in selected):
        selected=[];return finish("Blocked","initial_version")
    if any(not available(p,start_tick) for p in selected):
        selected=[];return finish("Blocked","initial_window")
    # Explicit bootstrap: search one admissible scored successor of an
    # unscored initial state. No invented zero for NA/Unknown.
    for n in range(horizon):
        tick=start_tick+n
        current=observe(selected,tick)
        if current["status"]=="Blocked":return finish("Blocked","current_guard")
        if len(selected)>=max_files:return finish("Stopped","file_cap")
        choices=[];counts={"budget":0,"window":0,"guard":0,"unscored":0}
        for p in sorted(set(docs)-set(selected)):
            s=selected+[p]
            if not available(p,tick):counts["window"]+=1;continue
            if cost(s)>max_tokens:counts["budget"]+=1;continue
            a=observe(s,tick)
            if a["status"]=="Blocked":counts["guard"]+=1;continue
            if a["status"]!="Known":counts["unscored"]+=1;continue
            choices.append((a["energy"],p,a))
        if not choices:
            trace.append({"tick":tick,"action":"wait" if cycle else "stop","rejected":counts,"tokens":cost(selected)})
            if cycle is not None and counts["window"]:continue
            return finish("Abstained" if current["status"]!="Known" else "Stopped","no_scored_candidate")
        val,p,a=min(choices,key=lambda x:(x[0],x[1]))
        gain=None if current["status"]!="Known" else current["energy"]-val
        if gain is not None and gain<=epsilon:
            trace.append({"tick":tick,"action":"wait" if cycle else "stop","rejected":counts,"tokens":cost(selected)})
            if cycle is not None:continue
            return finish("Stopped","no_positive_gain")
        selected.append(p)
        trace.append({"tick":tick,"action":"bootstrap" if gain is None else "acquire","path":p,"before":current["energy"],"after":val,"gain":gain,"tokens":cost(selected),"rejected":counts})
    return finish("Stopped","horizon")
