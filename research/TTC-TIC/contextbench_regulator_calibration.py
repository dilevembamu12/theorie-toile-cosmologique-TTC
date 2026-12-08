"""F6D calibration ONLY. Evaluation is not called by this program."""
import argparse,itertools,json,statistics,hashlib,time
from pathlib import Path
from contextbench_regulator_fixtures import generate,FAMILIES,SPLITS,canonical
from contextbench_hybrid_regulator import regulate
from contextbench_phase import Cycle,robust_window
from contextbench_baselines import rank
from contextbench_advanced_baselines import dense,graph_rank
from contextbench_embedding_calibration import MODEL,REVISION,embed,serialize
from contextbench_ablation import ByteTokenizer

GRID=tuple(itertools.product((0.,.5,1.,2.),(0.,.5,1.,2.),(0.,.25,1.)))
POLICIES=("fill","lexical_stop")
MODES=("fixed","adaptive")

def rankings(p,q,vectors):
    d=p["docs"]
    # Missing sources contribute no observed edges to graph only; regulator retains Unknown.
    return [rank(p["query"],d,"bm25",len(d)),dense(q,vectors,d),
            graph_rank(p["query"],d,{x:p["deps"].get(x,[]) for x in d})]

def predict(p,r,mode,params,policy):
    if policy not in POLICIES:raise ValueError("policy")
    beta,gamma,penalty=params
    args={k:p[k] for k in ("query","docs","deps","version","versions","required","max_files","horizon","windows")}
    args["cycle"]=Cycle(**p["cycle"]) if p["cycle"] else None
    return regulate(**args,rankings=r,tokenizer=ByteTokenizer(),max_tokens=p["max_bytes"],
                    mode=mode,beta=beta,gamma=gamma,penalty=penalty,
                    stop_threshold=None if policy=="fill" else 0.)

def evaluate(p,g,result):
    assert p["id"]==g["id"]
    s=result["paths"];gold=set(g["gold"])
    if result["status"]=="Stopped":
        assert len(set(s))==len(s) and set(s)<=set(p["docs"])
        assert len(s)<=p["max_files"] and set(p["required"])<=set(s)
        assert all(p["versions"].get(x)==p["version"] for x in s)
        assert result["tokens"]==len(serialize(s,p["docs"]).encode())<=p["max_bytes"]
        prefix=sorted(set(p["required"]))
        for t in result["trace"]:
            if t["action"]=="acquire":
                assert t["path"] not in prefix
                prefix.append(t["path"])
                if p["cycle"]:
                    cyc=Cycle(**p["cycle"])
                    assert robust_window(cyc,[cyc.observe(t["tick"])["phase"]],p["windows"][t["path"]])=="PASS"
            assert t["tokens"]==len(serialize(prefix,p["docs"]).encode())<=p["max_bytes"]
        assert prefix==s
    else:assert not s and result["tokens"] is None
    tp=len(set(s)&gold)
    return {"f1":2*tp/(len(s)+len(gold)),"precision":tp/len(s) if s else 0.,"recall":tp/len(gold),
            "bytes":result["tokens"] or 0,"files":len(s),"evaluations":result["candidate_evaluations"],
            "fallbacks":sum(t.get("score_mode")=="fallback" for t in result["trace"]),
            "status":result["status"]}

def summarize(rows):
    return {k:statistics.mean(r[k] for r in rows) for k in ("f1","precision","recall","bytes","files","evaluations","fallbacks")} | {"nonrelease":sum(r["status"]!="Stopped" for r in rows)}

def select(candidates):
    # Max macro-F1; fewer bytes; then lexicographic coefficient tuple.
    return min(candidates,key=lambda x:(-x["metrics"]["f1"],x["metrics"]["bytes"],tuple(x["params"])))

def run(out):
    import torch,transformers
    from transformers import AutoTokenizer,AutoModel
    torch.set_num_threads(1);torch.manual_seed(0);torch.use_deterministic_algorithms(True)
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False)
    model=AutoModel.from_pretrained(MODEL,revision=REVISION,trust_remote_code=False,use_safetensors=True).cpu().eval()
    candidates={(m,p,c):[] for m in MODES for p in POLICIES for c in GRID}
    ids=[]
    for family in FAMILIES:
        for i in range(SPLITS["calibration"][1]):
            p,g=generate("calibration",family,i);ids.append(p["id"])
            paths=sorted(p["docs"]);vv,counts=embed(model,tok,[p["query"]]+[x+" "+p["docs"][x] for x in paths])
            assert max(counts)<=256
            r=rankings(p,vv[0],dict(zip(paths,vv[1:])))
            for (m,policy,c),rows in candidates.items():
                result=predict(p,r,m,c,policy)
                rows.append(evaluate(p,g,result))
    groups={}
    for m in MODES:
        for policy in POLICIES:
            key=m+"/"+policy
            groups[key]=[{"params":list(c),"metrics":summarize(candidates[m,policy,c])} for c in GRID]
    frozen={"status":"calibration_selected_not_evaluated","model":MODEL,"revision":REVISION,
            "scenario_ids_sha256":hashlib.sha256(canonical(ids)).hexdigest(),
            "selections":{k:select(v) for k,v in groups.items()},
            "scenario_count":len(ids),"grid_size_per_group":len(GRID)}
    report={"frozen":frozen,"groups":groups,"executions":len(ids)*len(candidates),"torch":torch.__version__,"transformers":transformers.__version__}
    out.mkdir(parents=True,exist_ok=True)
    (out/"calibration.json").write_bytes(canonical(report))
    (out/"selected.json").write_bytes(canonical(frozen))
    print(json.dumps(frozen,sort_keys=True))
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);run(a.parse_args().out)
