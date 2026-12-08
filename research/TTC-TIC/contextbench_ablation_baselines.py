"""F3: same synthetic fixtures, fixed ranking baselines, common admission."""
import argparse,json,statistics
from pathlib import Path
from contextbench_ablation import fixture,allowed,observe,cost,f1,oracle,greedy
from contextbench_baselines import rank
from contextbench_advanced_baselines import graph_rank,fuse,dense
from contextbench_embedding_calibration import MODEL,REVISION,embed

def choose(f,ranking):
    s=[];trace=[]
    for t in range(f["horizon"]):
        if len(s)>=f["max_files"]:break
        p=next((p for p in ranking if allowed(f,s,p,t) and observe(f,[*s,p],t)["status"]=="Known"),None)
        if p is None:
            if f["cycle"] is None:break
            continue
        s.append(p);trace.append((t,p))
    return s,trace

def compare(f,gold,q,vectors):
    d=f["docs"];query=f["query"]
    rs={m:rank(query,d,m,len(d)) for m in ("random","tfidf","bm25","rrf")}
    rs["graph"]=graph_rank(query,d,f["deps"])
    rs["dense"]=dense(q,vectors,d)
    rs["hybrid"]=fuse([rs[m] for m in ("bm25","dense","graph")],d)
    bound,_=oracle(f,gold)
    out={}
    for m,r in rs.items():
        s,tr=choose(f,r)
        prefix=[]
        for t,p in tr:
            assert allowed(f,prefix,p,t);prefix.append(p)
        v=f1(s,gold)
        assert v<=bound+1e-12 and cost(f,s)<=f["max_tokens"]
        out[m]={"f1":v,"paths":s,"trace":tr,"bytes":cost(f,s)}
    for m,k in (("ttc111",2),("ttc111-k0",0)):
        s,tr=greedy(f,"111",k)
        out[m]={"f1":f1(s,gold),"paths":s,"trace":tr,"bytes":cost(f,s)}
    return out

def run(out):
    import torch
    from transformers import AutoTokenizer,AutoModel
    torch.set_num_threads(1);torch.manual_seed(0);torch.use_deterministic_algorithms(True)
    tokenizer=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
    model=AutoModel.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,use_safetensors=True).cpu().eval()
    rows=[]
    for seed in range(64):
        f0,_=fixture(1009+7919*seed,False)
        paths=sorted(f0["docs"])
        vv,counts=embed(model,tokenizer,[f0["query"]]+[p+" "+f0["docs"][p] for p in paths])
        assert max(counts)<=256
        vectors=dict(zip(paths,vv[1:]))
        for cyclic in (False,True):
            f,g=fixture(1009+7919*seed,cyclic)
            assert f["docs"]==f0["docs"]
            rows.append({"seed":seed,"cyclic":cyclic,"arms":compare(f,g,vv[0],vectors)})
    summary={}
    for cyclic in (False,True):
        rr=[r for r in rows if r["cyclic"]==cyclic]
        summary[str(cyclic)]={m:{"mean_f1":statistics.mean(r["arms"][m]["f1"] for r in rr),
                                 "mean_bytes":statistics.mean(r["arms"][m]["bytes"] for r in rr),
                                 "mean_files":statistics.mean(len(r["arms"][m]["paths"]) for r in rr)} for m in rr[0]["arms"]}
    report={"status":"synthetic_only","model":MODEL,"revision":REVISION,"scenarios":len(rows),"summary":summary,"rows":rows}
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary,sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);run(p.parse_args().out)
