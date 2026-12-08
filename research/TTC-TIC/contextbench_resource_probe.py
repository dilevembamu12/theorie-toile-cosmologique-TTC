"""A05.05.A: development-only resource instrumentation.
Fresh process per method/policy; common byte-budget policy unchanged."""
import argparse,json,os,platform,resource,statistics,time,subprocess,sys
from pathlib import Path
from contextbench_regulator_fixtures import generate,FAMILIES,SPLITS,canonical
from contextbench_regulator_calibration import predict,evaluate
from contextbench_regulator_evaluation import load_freeze
from contextbench_embedding_calibration import MODEL,REVISION,embed,serialize
from contextbench_baselines import rank
from contextbench_advanced_baselines import dense,graph_rank,fuse

METHODS=("bm25","tfidf","dense","graph","hybrid_rrf","rank_fusion","fixed","adaptive","cost_control")
POLICIES=("fill","lexical_stop")
REPEATS=3

def timed(fn):
    t=time.perf_counter_ns();c=time.process_time_ns()
    value=fn()
    return value,{"wall_ns":time.perf_counter_ns()-t,"cpu_ns":time.process_time_ns()-c}

def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

def quantiles(values):
    if not values:raise ValueError("empty measurements")
    s=sorted(values)
    return {"median":statistics.median(s),"p95":s[(95*len(s)+99)//100-1],"min":s[0],"max":s[-1]}

def retrieve(p,method,model,tok):
    d=p["docs"];q=p["query"];paths=sorted(d);n=len(d)
    if method in ("bm25","tfidf"):return [rank(q,d,method,n)]
    if method=="graph":return [graph_rank(q,d,{x:p["deps"].get(x,[]) for x in d})]
    v,counts=embed(model,tok,[q]+[x+" "+d[x] for x in paths])
    if max(counts)>256:raise ValueError("unexpected truncation")
    dr=dense(v[0],dict(zip(paths,v[1:])),d)
    if method=="dense":return [dr]
    rs=[rank(q,d,"bm25",n),dr,graph_rank(q,d,{x:p["deps"].get(x,[]) for x in d})]
    return [fuse(rs,d)] if method=="hybrid_rrf" else rs

def params_for(method,policy,f):
    if method in ("fixed","adaptive"):return method,tuple(f["selections"][method+"/"+policy]["params"])
    if method=="cost_control":return "rank",(0,0,f["selections"]["adaptive/"+policy]["params"][2])
    return "rank",(0,0,0)

def worker(method,policy,out,snapshot):
    from transformers import AutoTokenizer
    import transformers
    f,h=load_freeze()
    needs_model=method not in ("bm25","tfidf","graph")
    start_rss=rss()
    tok,tokenizer_time=timed(lambda:AutoTokenizer.from_pretrained(snapshot,local_files_only=True,trust_remote_code=False))
    model=None;model_time=None;torch_version=None
    if needs_model:
        import torch
        from transformers import AutoModel
        torch.set_num_threads(1);torch.manual_seed(0);torch.use_deterministic_algorithms(True)
        model,model_time=timed(lambda:AutoModel.from_pretrained(snapshot,local_files_only=True,trust_remote_code=False,use_safetensors=True).cpu().eval())
        torch_version=torch.__version__
    mode,params=params_for(method,policy,f)
    rows=[]
    # First invocation separately reported; no claim that OS page cache is cold.
    for family in FAMILIES:
        for i in range(SPLITS["development"][1]):
            p,g=generate("development",family,i)
            previous=None
            for rep in range(REPEATS):
                r,rt=timed(lambda:retrieve(p,method,model,tok))
                res,pt=timed(lambda:predict(p,r,mode,params,policy))
                # Evaluation and measurement tokenization excluded from pipeline timer.
                m=evaluate(p,g,res)
                if previous is not None:assert previous==res["paths"]
                previous=res["paths"]
                encoded=None
                if res["status"]=="Stopped":
                    encoded=len(tok.encode(serialize(res["paths"],p["docs"]),add_special_tokens=False,truncation=False))
                rows.append({"id":p["id"],"family":family,"repeat":rep,"retrieval":rt,"regulation":pt,
                             "pipeline_wall_ns":rt["wall_ns"]+pt["wall_ns"],"pipeline_cpu_ns":rt["cpu_ns"]+pt["cpu_ns"],
                             "encoder_context_tokens":encoded,"metrics":m})
    warm=rows[1:]
    report={"method":method,"policy":policy,"params":params,"freeze_sha256":h,"model":MODEL,"revision":REVISION,
            "tokenizer_load":tokenizer_time,"model_load":model_time,"first_invocation":rows[0],
            "process_peak_rss_kib_linux":rss(),"initial_peak_rss_kib_linux":start_rss,
            "torch":torch_version,"transformers":transformers.__version__,"python":platform.python_version(),
            "machine":platform.machine(),"logical_cpus":os.cpu_count(),"rows":rows,
            "warm_summary":{key:quantiles([r[key] for r in warm]) for key in ("pipeline_wall_ns","pipeline_cpu_ns")}}
    out.write_bytes(canonical(report))

def run(out):
    from huggingface_hub import snapshot_download
    out.mkdir(parents=True,exist_ok=True)
    snapshot,download_time=timed(lambda:snapshot_download(MODEL,revision=REVISION,allow_patterns=["config.json","model.safetensors","tokenizer.json","tokenizer_config.json","special_tokens_map.json","vocab.txt"]))
    reports=[]
    for method in METHODS:
        for policy in POLICIES:
            path=out/(method+"-"+policy+".json")
            t=time.perf_counter_ns()
            subprocess.run([sys.executable,__file__,"--worker",method,policy,"--out",str(path),"--snapshot",snapshot],check=True)
            elapsed=time.perf_counter_ns()-t
            r=json.loads(path.read_bytes())
            assert len(r["rows"])==72*REPEATS
            reports.append({"method":method,"policy":policy,"worker_wall_ns":elapsed,
                            "process_peak_rss_kib_linux":r["process_peak_rss_kib_linux"],"warm_summary":r["warm_summary"],
                            "mean_f1":statistics.mean(x["metrics"]["f1"] for x in r["rows"]),
                            "mean_bytes":statistics.mean(x["metrics"]["bytes"] for x in r["rows"]),
                            "mean_encoder_context_tokens":statistics.mean(x["encoder_context_tokens"] or 0 for x in r["rows"])})
    result={"status":"synthetic_development_resources_only","download_or_cache_lookup":download_time,"groups":reports,
            "pipeline_measurements":sum(72*REPEATS for _ in reports),"limitations":["encoder tokenizer not downstream LLM","byte caps unchanged","no OS cache flush","process peak includes imports tokenizer and evaluator","not task success or total task cost","dense corpus embeddings recomputed per invocation","no production indexing or network latency"]}
    (out/"summary.json").write_bytes(canonical(result));print(json.dumps(result))
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);a.add_argument("--worker",nargs=2);a.add_argument("--snapshot");v=a.parse_args()
    if v.worker:worker(*v.worker,v.out,v.snapshot)
    else:run(v.out)
