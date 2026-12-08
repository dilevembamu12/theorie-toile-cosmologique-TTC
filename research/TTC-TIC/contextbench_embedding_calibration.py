"""A05.03.C: CPU embedding and resource calibration on synthetic fixtures only."""
import argparse,hashlib,json,platform,resource,time,math
from pathlib import Path
from contextbench_baselines import rank
from contextbench_advanced_baselines import dense,import_graph,graph_rank,fuse
MODEL="sentence-transformers/all-MiniLM-L6-v2"
REVISION="1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
DOCS={"invoice.py":"def calculate_invoice(quantity, price, tax): return quantity * price * (1 + tax)",
      "garden.py":"def water_flowers(soil): return soil.moisture",
      "network.py":"def connect_socket(host, port): return socket.create_connection((host, port))",
      "tax.py":"def sales_tax(amount, rate): return amount * rate",
      "payment.py":"def settle_payment(invoice, amount): return invoice.balance - amount",
      "plants.py":"def plant_seed(seed, soil): return soil.insert(seed)"}
QUERY="Find the implementation that computes the total price including sales tax."
def serialize(paths,docs):
    return json.dumps([{"path":p,"content":docs[p]} for p in paths],ensure_ascii=False,separators=(",",":"))
def pack(ranking,docs,tokenizer,max_files,max_tokens):
    if type(max_files) is not int or type(max_tokens) is not int or min(max_files,max_tokens)<0:raise ValueError("invalid budget")
    if len(set(ranking))!=len(ranking) or not set(ranking)<=set(docs):raise ValueError("invalid ranking")
    selected=[]
    def cost(p):return len(tokenizer.encode(serialize(p,docs),add_special_tokens=False,truncation=False))
    if cost([])>max_tokens:raise ValueError("budget below empty serialization")
    for p in ranking:
        if len(selected)>=max_files:break
        if cost(selected+[p])<=max_tokens:selected.append(p)
    return {"paths":selected,"tokens":cost(selected),"bytes":len(serialize(selected,docs).encode())}
def embed(model,tokenizer,texts,max_length=256):
    import torch
    # Explicit truncation for this bounded prototype; record lost input tokens.
    counts=[len(tokenizer.encode(t,add_special_tokens=True,truncation=False)) for t in texts]
    batch=tokenizer(texts,padding=True,truncation=True,max_length=max_length,return_tensors="pt")
    with torch.inference_mode():
        h=model(**batch).last_hidden_state
        mask=batch["attention_mask"].unsqueeze(-1).to(h.dtype)
        v=(h*mask).sum(1)/mask.sum(1).clamp(min=1)
        v=torch.nn.functional.normalize(v,p=2,dim=1)
    return v.tolist(),counts
def run(out):
    import torch,transformers
    from transformers import AutoTokenizer,AutoModel
    from huggingface_hub import HfApi,snapshot_download
    torch.set_num_threads(1);torch.manual_seed(0);torch.use_deterministic_algorithms(True)
    if HfApi().model_info(MODEL,revision=REVISION).sha!=REVISION:raise ValueError("model revision mismatch")
    start=time.perf_counter()
    snapshot=Path(snapshot_download(MODEL,revision=REVISION,allow_patterns=["config.json","model.safetensors","tokenizer.json","tokenizer_config.json","special_tokens_map.json","vocab.txt"]))
    hashes={}
    for p in sorted(snapshot.iterdir()):
        if p.is_file():
            with p.open("rb") as f:hashes[p.name]=hashlib.file_digest(f,"sha256").hexdigest()
    if "model.safetensors" not in hashes:raise ValueError("missing safe weights")
    tokenizer=AutoTokenizer.from_pretrained(snapshot,local_files_only=True,trust_remote_code=False)
    model=AutoModel.from_pretrained(snapshot,local_files_only=True,trust_remote_code=False,use_safetensors=True).cpu().eval()
    load_seconds=time.perf_counter()-start
    paths=sorted(DOCS)
    t=time.perf_counter();vv,counts=embed(model,tokenizer,[QUERY]+[p+" "+DOCS[p] for p in paths]);embedding_seconds=time.perf_counter()-t
    vectors=dict(zip(paths,vv[1:]));q=vv[0]
    if any(len(v)!=384 or not all(math.isfinite(x) for x in v) for v in vv):raise ValueError("invalid embeddings")
    vv2,_=embed(model,tokenizer,[QUERY]+[p+" "+DOCS[p] for p in paths])
    repeat_max=max(abs(a-b) for v,w in zip(vv,vv2) for a,b in zip(v,w))
    if repeat_max>1e-6:raise ValueError("repeatability tolerance")
    timings={};rankings={}
    for m in ("random","tfidf","bm25","rrf"):
        t=time.perf_counter();rankings[m]=rank(QUERY,DOCS,m,len(DOCS));timings[m]=time.perf_counter()-t
    t=time.perf_counter();rankings["dense"]=dense(q,vectors,DOCS);timings["dense"]=time.perf_counter()-t
    t=time.perf_counter();edges,errors=import_graph(DOCS);rankings["graph"]=graph_rank(QUERY,DOCS,edges);timings["graph"]=time.perf_counter()-t
    t=time.perf_counter();rankings["hybrid"]=fuse([rankings[m] for m in ("bm25","dense","graph")],DOCS);timings["hybrid"]=time.perf_counter()-t
    results={m:pack(r,DOCS,tokenizer,3,128) for m,r in rankings.items()}
    report={"status":"synthetic_calibration_only","model":MODEL,"revision":REVISION,"file_sha256":hashes,
            "torch":torch.__version__,"transformers":transformers.__version__,"python":platform.python_version(),"machine":platform.machine(),
            "dimension":len(q),"cpu_threads":1,"input_token_counts":counts,"encoder_limit":256,"truncated_inputs":sum(c>256 for c in counts),
            "repeat_max_abs_delta":repeat_max,"load_seconds_including_download":load_seconds,"embedding_seconds":embedding_seconds,
            "rank_seconds":timings,"process_peak_rss_kib_linux":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "budget":{"files":3,"serialized_context_tokens":128,"tokenizer":MODEL,"special_tokens":False},
            "methods":results,"graph_edges":sum(map(len,edges.values())),"graph_parse_errors":errors,
            "limitations":["synthetic data only; no gold or real mission","encoder tokenizer not downstream LLM tokenizer","full prompt overhead not counted","single process peak RSS not per method","shared stages and single measurements not fair end-to-end benchmark","general-language embedding model not validated for code retrieval","no chunking; truncation tracked"]}
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","dimension","truncated_inputs","repeat_max_abs_delta","process_peak_rss_kib_linux","methods")},sort_keys=True))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);run(p.parse_args().out)
