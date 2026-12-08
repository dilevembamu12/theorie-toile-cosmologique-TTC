"""F5: matched caps and common fill policy; synthetic only."""
import argparse,json,statistics
from pathlib import Path
from contextbench_ablation import fixture,allowed,observe,cost,f1,score
from contextbench_baselines import rank
from contextbench_advanced_baselines import dense,graph_rank,fuse
from contextbench_embedding_calibration import MODEL,REVISION,embed

def select(f,ranking=None,k=0):
    s=[];tr=[]
    for t in range(f["horizon"]):
        if len(s)>=f["max_files"]:break
        choices=[]
        for p in sorted(f["docs"]):
            if not allowed(f,s,p,t):continue
            a=observe(f,[*s,p],t)
            if a["status"]!="Known":continue
            v=ranking.index(p) if ranking is not None else score(a,"111",k)
            choices.append((v,p))
        if not choices:
            if f["cycle"] is None:break
            continue
        _,p=min(choices);s.append(p);tr.append((t,p))
    return s,tr

def compare(f,gold,q,vectors):
    d=f["docs"]
    rankings={m:rank(f["query"],d,m,len(d)) for m in ("random","tfidf","bm25","rrf")}
    rankings["dense"]=dense(q,vectors,d)
    rankings["graph"]=graph_rank(f["query"],d,f["deps"])
    rankings["hybrid"]=fuse([rankings[m] for m in ("bm25","dense","graph")],d)
    out={}
    for m in [*rankings,"ttc111","ttc111-k0"]:
        s,tr=select(f,rankings.get(m),2 if m=="ttc111" else 0)
        prefix=[]
        for t,p in tr:
            assert allowed(f,prefix,p,t);prefix.append(p)
        assert cost(f,s)<=f["max_tokens"] and len(s)<=f["max_files"]
        out[m]={"paths":s,"trace":tr,"bytes":cost(f,s),"f1":f1(s,gold)}
    return out

def run(out):
    import torch
    from transformers import AutoTokenizer,AutoModel
    torch.set_num_threads(1);torch.manual_seed(0);torch.use_deterministic_algorithms(True)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
    model=AutoModel.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,use_safetensors=True).cpu().eval()
    rows=[]
    for seed in range(64):
        f0,_=fixture(1009+7919*seed,False)
        paths=sorted(f0["docs"])
        vv,counts=embed(model,tok,[f0["query"]]+[p+" "+f0["docs"][p] for p in paths])
        assert max(counts)<=256
        for cyclic in (False,True):
            f,g=fixture(1009+7919*seed,cyclic)
            assert f["docs"]==f0["docs"]
            for cap in (1,2,3):
                for byte_cap in (100,130,160):
                    ff=dict(f,max_files=cap,max_tokens=byte_cap)
                    arms=compare(ff,g,vv[0],dict(zip(paths,vv[1:])))
                    if not cyclic:assert arms["ttc111"]==arms["ttc111-k0"]
                    rows.append({"seed":seed,"cyclic":cyclic,"file_cap":cap,"byte_cap":byte_cap,"arms":arms})
    summary={}
    for cyclic in (False,True):
        for cap in (1,2,3):
            for budget in (100,130,160):
                rr=[r for r in rows if (r["cyclic"],r["file_cap"],r["byte_cap"])==(cyclic,cap,budget)]
                summary[f"{cyclic}/{cap}/{budget}"]={m:{"mean_f1":statistics.mean(r["arms"][m]["f1"] for r in rr),"mean_bytes":statistics.mean(r["arms"][m]["bytes"] for r in rr),"mean_files":statistics.mean(len(r["arms"][m]["paths"]) for r in rr)} for m in rr[0]["arms"]}
    report={"status":"synthetic_only","rows":rows,"summary":summary,"model":MODEL,"revision":REVISION}
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(summary,sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);run(p.parse_args().out)
