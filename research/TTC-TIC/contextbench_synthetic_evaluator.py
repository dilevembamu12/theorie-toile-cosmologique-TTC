"""A04.04 synthetic evaluator contract; not a live ContextBench scorer."""
import hashlib,json,re
def digest(raw):return hashlib.sha256(raw).hexdigest()
def parse(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError("duplicate JSON key")
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique)
def validate(raw):
    d=parse(raw)
    if type(d) is not dict or set(d)!={"mission_id","paths"}:raise ValueError("schema")
    if type(d["mission_id"]) is not str or not re.fullmatch(r"synthetic-[a-z0-9-]{1,64}",d["mission_id"]):raise ValueError("synthetic mission only")
    paths=d["paths"]
    if type(paths) is not list or len(paths)>1000:raise ValueError("path list")
    if any(type(p) is not str or not p or len(p)>512 or p.startswith("/") or any(x in ("",".","..") for x in p.split("/")) or any(ord(c)<32 for c in p) or "\\" in p for p in paths):raise ValueError("invalid path")
    if len(set(paths))!=len(paths):raise ValueError("duplicate path")
    return d
def evaluate(response,expected_digest,reference):
    if digest(response)!=expected_digest:raise ValueError("response integrity")
    a,b=validate(response),validate(reference)
    if a["mission_id"]!=b["mission_id"]:raise ValueError("mission mismatch")
    x,y=set(a["paths"]),set(b["paths"])
    if not y:raise ValueError("empty reference unsupported")
    tp=len(x&y)
    precision=tp/len(x) if x else 0.0
    recall=tp/len(y)
    f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
    return dict(status="synthetic_only",mission_id=a["mission_id"],response_sha256=expected_digest,precision=precision,recall=recall,f1=f1)
