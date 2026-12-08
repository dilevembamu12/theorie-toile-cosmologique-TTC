"""Frozen synthetic evaluation; no calibration search."""
import argparse,json,hashlib
from pathlib import Path
from contextbench_regulator_calibration import rankings,predict,evaluate,summarize,GRID,POLICIES,MODES
from contextbench_regulator_fixtures import generate,FAMILIES,SPLITS,canonical
from contextbench_embedding_calibration import MODEL,REVISION,embed
from contextbench_baselines import rank
from contextbench_advanced_baselines import fuse

FREEZE=Path(__file__).parent/"evidence/R09-A05/F6D2-frozen.json"
def load_freeze():
    raw=FREEZE.read_bytes();f=json.loads(raw)
    if f["status"]!="frozen_before_evaluation" or f["evaluation_scored"] or f["revision"]!=REVISION or f["model"]!=MODEL:raise ValueError("invalid freeze")
    if set(f["selections"])!={m+"/"+p for m in MODES for p in POLICIES}:raise ValueError("missing selections")
    if any(tuple(v["params"]) not in GRID for v in f["selections"].values()):raise ValueError("invalid coefficients")
    return f,hashlib.sha256(raw).hexdigest()

def compare(p,g,r,f):
    d=p["docs"];q=p["query"]
    refs={"random":[rank(q,d,"random",len(d))],"tfidf":[rank(q,d,"tfidf",len(d))],
          "bm25":[r[0]],"dense":[r[1]],"graph":[r[2]],"rrf":[rank(q,d,"rrf",len(d))],
          "hybrid_rrf":[fuse(r,d)],"rank_fusion":r}
    out={}
    for policy in POLICIES:
        arms={k:("rank",(0,0,0),v) for k,v in refs.items()}
        for m in MODES:
            params=tuple(f["selections"][m+"/"+policy]["params"])
            arms[m]=(m,params,r)
            arms[m+"_cost_control"]=("rank",(0,0,params[2]),r)
        for name,(mode,params,rs) in arms.items():
            res=predict(p,rs,mode,params,policy)
            metrics=evaluate(p,g,res)
            out[policy+"/"+name]={"metrics":metrics,"paths":res["paths"],
                "trajectory":[[t["tick"],t["action"],t.get("path")] for t in res["trace"]],"reason":res["reason"]}
        if f["selections"]["fixed/"+policy]["params"]==f["selections"]["adaptive/"+policy]["params"] and not any(f["selections"]["fixed/"+policy]["params"][:2]):
            assert out[policy+"/fixed"]==out[policy+"/adaptive"]==out[policy+"/fixed_cost_control"]
    return out

def run(out):
    import torch,transformers
    from transformers import AutoTokenizer,AutoModel
    f,h=load_freeze()
    torch.set_num_threads(1);torch.manual_seed(0);torch.use_deterministic_algorithms(True)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
    model=AutoModel.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,use_safetensors=True).cpu().eval()
    rows=[]
    for family in FAMILIES:
        for i in range(SPLITS["evaluation"][1]):
            p,g=generate("evaluation",family,i)
            paths=sorted(p["docs"]);vv,counts=embed(model,tok,[p["query"]]+[x+" "+p["docs"][x] for x in paths])
            assert max(counts)<=256
            r=rankings(p,vv[0],dict(zip(paths,vv[1:])))
            rows.append({"id":p["id"],"family":family,"arms":compare(p,g,r,f)})
    groups={}
    for family in ("all",*FAMILIES):
        subset=[x for x in rows if family=="all" or x["family"]==family]
        groups[family]={m:summarize([x["arms"][m]["metrics"] for x in subset]) for m in subset[0]["arms"]}
    report={"status":"synthetic_exploratory_evaluation","freeze_sha256":h,"model":MODEL,"revision":REVISION,
            "scenarios":len(rows),"executions":sum(len(x["arms"]) for x in rows),"groups":groups,"rows":rows,
            "torch":torch.__version__,"transformers":transformers.__version__}
    out.mkdir(parents=True,exist_ok=True);(out/"report.json").write_bytes(canonical(report))
    print(json.dumps({k:report[k] for k in ("status","scenarios","executions","freeze_sha256")}))
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);run(a.parse_args().out)
