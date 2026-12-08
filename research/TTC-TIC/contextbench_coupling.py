"""A05.04.D: R08.A potential and discrete acquisition adapter.
Synthetic only. No inferred cycle, no unknown-to-zero substitution.
"""
import math
from contextbench_tension import profile as tension
from contextbench_coherence import profile as coherence
from contextbench_phase import phase_distance, robust_window

def energy(x,c,phi,k):
    if any(not math.isfinite(v) for v in (x,c,k)) or not (0<=x<=1 and 0<=c<=1 and 0<=k<=4):
        raise ValueError("invalid normalized state")
    if phi is None:return .5*(x*x+c*c)
    if not math.isfinite(phi):raise ValueError("invalid angle")
    return .5*(x*x+c*c)+(1+k*x*c)*(1-math.cos(phi))

def gradient(x,c,phi,k):
    energy(x,c,phi,k)
    if phi is None:return (x,c,None)
    a=1-math.cos(phi)
    return (x+k*c*a,c+k*x*a,(1+k*x*c)*math.sin(phi))

def step(x,c,phi,k,h=.025):
    if not math.isfinite(h) or not 0<h<=1/(1+3*k):raise ValueError("step outside bound")
    gx,gc,gp=gradient(x,c,phi,k)
    clip=lambda v:max(0.,min(1.,v))
    return clip(x-h*gx),clip(c-h*gc),None if phi is None else phi-h*gp

def assess(query,docs,selected,deps,version,versions,required,*,cycle=None,tick=None,target=None,k=1):
    t=tension(query,docs,selected,required)
    c=coherence(docs,selected,deps,version,versions)
    result={"tension":t,"coherence":c,"phase":{"status":"NA","value":None},"energy":None}
    if cycle is not None:
        if tick is None or target is None:
            result["phase"]={"status":"Unknown","value":None}
        else:
            p=cycle.observe(tick)["phase"]
            result["phase"]={"status":"Known","value":2*math.pi*phase_distance(cycle,p,target)/cycle.period}
    elif tick is not None or target is not None:raise ValueError("cycle required")
    if t["contract"]["status"]!="PASS" or c["version"]["status"] not in ("PASS","NA"):
        result["status"]="Blocked";return result
    if t["information"]["status"]!="Known" or c["structural"]["status"]!="Known" or result["phase"]["status"]=="Unknown":
        result["status"]="Unscored";return result
    result["status"]="Known"
    result["energy"]=energy(t["information"]["value"],1-c["structural"]["value"],result["phase"]["value"],k)
    return result

def candidates(query,docs,selected,deps,version,versions,required,max_files,*,cycle=None,tick=None,target=None,windows=None,k=1):
    if type(max_files) is not int or max_files<0:raise ValueError("invalid budget")
    if cycle is None and windows is not None:raise ValueError("cycle required")
    if cycle is not None and (windows is None or set(windows)!=set(docs)):raise ValueError("window coverage")
    base=assess(query,docs,selected,deps,version,versions,required,cycle=cycle,tick=tick,target=target,k=k)
    if base["status"]!="Known" or len(selected)>=max_files:return {"base":base,"ranked":[]}
    ranked=[]
    for p in sorted(set(docs)-set(selected)):
        if cycle is not None and robust_window(cycle,[cycle.observe(tick)["phase"]],windows[p])!="PASS":continue
        a=assess(query,docs,[*selected,p],deps,version,versions,required,cycle=cycle,tick=tick,target=target,k=k)
        if a["status"]=="Known":ranked.append({"path":p,"gain":base["energy"]-a["energy"]})
    return {"base":base,"ranked":sorted(ranked,key=lambda r:(-r["gain"],r["path"]))}
