"""Synthetic paired factorial pilot, independent F1 evaluation.
All arms share guards, state admission, budget, and periodic availability.
"""
import json,math,random,statistics,argparse
from pathlib import Path
from contextbench_regulation import regulate
from contextbench_coupling import assess
from contextbench_phase import Cycle,robust_window
from contextbench_embedding_calibration import serialize

class ByteTokenizer:
    def encode(self,text,**kwargs):return list(text.encode("utf-8"))

def potential(x,c,phi,mask,k):
    a,b,d=map(int,mask)
    q=0 if phi is None else 1-math.cos(phi)
    return a*.5*x*x+d*.5*c*c+b*q+a*b*d*k*x*c*q

def fixture(seed,cyclic):
    rng=random.Random(seed)
    paths=[f"f{i}.py" for i in range(6)]
    # Independent synthetic task relevance labels; distractors may share terms.
    gold=set(rng.sample(paths,2))
    docs={p:" ".join(rng.sample(["invoice","tax","total","payment","garden","socket"],rng.randint(1,4))) for p in paths}
    for p in sorted(gold):docs[p]+=" invoice tax"
    deps={p:sorted(rng.sample([q for q in paths if q!=p],rng.randint(1,2))) for p in paths}
    versions={p:"v1" for p in paths}
    bad=rng.choice([p for p in paths if p not in gold]);versions[bad]="v2"
    return dict(query="invoice tax total",docs=docs,deps=deps,version="v1",versions=versions,required=[],
                tokenizer=ByteTokenizer(),max_files=3,max_tokens=160,cycle=Cycle("synthetic",3,0,"v1") if cyclic else None,
                windows={p:sorted(rng.sample(range(3),2)) for p in paths} if cyclic else None,
                target=0 if cyclic else None,horizon=5),gold

def cost(f,s):return len(f["tokenizer"].encode(serialize(s,f["docs"]),add_special_tokens=False,truncation=False))
def allowed(f,s,p,t):
    return (p not in s and len(s)<f["max_files"] and cost(f,[*s,p])<=f["max_tokens"]
            and f["versions"].get(p)==f["version"]
            and (f["cycle"] is None or robust_window(f["cycle"],[f["cycle"].observe(t)["phase"]],f["windows"][p])=="PASS"))
def observe(f,s,t):
    return assess(f["query"],f["docs"],s,f["deps"],f["version"],f["versions"],f["required"],
                  cycle=f["cycle"],tick=t if f["cycle"] else None,target=f["target"],k=0)
def score(a,mask,k):
    if a["status"]!="Known":return None
    return potential(a["tension"]["information"]["value"],1-a["coherence"]["structural"]["value"],a["phase"]["value"],mask,k)
def greedy(f,mask,k):
    s=[];trace=[]
    for t in range(f["horizon"]):
        if len(s)>=f["max_files"]:break
        old=score(observe(f,s,t),mask,k)
        choices=[]
        for p in sorted(f["docs"]):
            if allowed(f,s,p,t):
                v=score(observe(f,[*s,p],t),mask,k)
                if v is not None:choices.append((v,p))
        if not choices:
            if f["cycle"]:continue
            break
        v,p=min(choices)
        if old is not None and old-v<=1e-12:
            if f["cycle"]:continue
            break
        s.append(p);trace.append((t,p))
    return s,trace
def f1(s,gold):
    return 2*len(set(s)&gold)/(len(s)+len(gold))
def oracle(f,gold):
    # Label-aware evaluation-only upper bound, not deployable retrieval.
    best=(0.,[])
    def walk(s,t):
        nonlocal best
        v=f1(s,gold)
        if v>best[0]:best=(v,s.copy())
        if t==f["horizon"] or len(s)==f["max_files"]:return
        walk(s,t+1)
        for p in sorted(f["docs"]):
            if allowed(f,s,p,t) and observe(f,[*s,p],t)["status"]=="Known":walk([*s,p],t+1)
    walk([],0);return best
def run(n=64):
    rows=[]
    masks=[f"{i:03b}" for i in range(8)]
    for cyclic in (False,True):
        for seed in range(n):
            f,gold=fixture(1009+7919*seed,cyclic)
            bound,_=oracle(f,gold)
            outcomes={}
            for name,mask,k in [(m,m,2) for m in masks]+[("111-k0","111",0)]:
                s,tr=greedy(f,mask,k)
                assert cost(f,s)<=f["max_tokens"] and len(s)<=f["max_files"]
                prefix=[]
                for t,p in tr:
                    assert allowed(f,prefix,p,t)
                    prefix.append(p)
                v=f1(s,gold);assert v<=bound+1e-12
                outcomes[name]={"f1":v,"paths":s,"trace":tr,"tokens":cost(f,s)}
            actual=regulate(**f,k=2)
            assert actual["paths"]==outcomes["111"]["paths"]
            assert [(t["tick"],t["path"]) for t in actual["trace"] if "path" in t]==outcomes["111"]["trace"]
            if not cyclic:assert outcomes["111"]==outcomes["101"]==outcomes["111-k0"]
            rows.append({"cyclic":cyclic,"seed":seed,"oracle_f1":bound,"arms":outcomes})
    summary={}
    for cyclic in (False,True):
        subset=[r for r in rows if r["cyclic"]==cyclic]
        means={m:statistics.mean(r["arms"][m]["f1"] for r in subset) for m in masks+["111-k0"]}
        contrast=means["111"]-means["110"]-means["101"]-means["011"]+means["100"]+means["010"]+means["001"]-means["000"]
        summary[str(cyclic)]={"mean_f1":means,"interaction_contrast":contrast,"coupling_delta":means["111"]-means["111-k0"],
                              "oracle_mean_f1":statistics.mean(r["oracle_f1"] for r in subset),
                              "equivalence_matches":len(subset)}
    return {"status":"synthetic_only","scenarios":len(rows),"arm_executions":len(rows)*9,"summary":summary,"rows":rows}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    r=run();a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},sort_keys=True))
