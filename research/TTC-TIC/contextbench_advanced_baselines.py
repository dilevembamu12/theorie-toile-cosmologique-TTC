"""Advanced baseline adapters: dense vectors supplied by a trusted encoder,
Python import graph, personalized PageRank, RRF, common UTF-8 byte budget.
No labels, no code execution, no live corpus access.
"""
import ast,collections,math
from pathlib import PurePosixPath
from contextbench_baselines import rank

def dense(query_vector,vectors,docs):
    if set(vectors)!=set(docs):raise ValueError("vector coverage mismatch")
    def unit(v):
        if not v or any(not math.isfinite(x) for x in v):raise ValueError("invalid vector")
        norm=math.hypot(*v)
        if not norm or not math.isfinite(norm):raise ValueError("invalid norm")
        return [x/norm for x in v]
    q=unit(query_vector)
    scores={}
    for p,v in vectors.items():
        if len(v)!=len(q):raise ValueError("dimension mismatch")
        scores[p]=sum(a*b for a,b in zip(q,unit(v)))
    return sorted(docs,key=lambda p:(-scores[p],p))

def import_graph(docs):
    """Resolve unambiguous absolute and relative imports in Python only."""
    modules=collections.defaultdict(list)
    for p in sorted(docs):
        if p.endswith(".py"):
            parts=list(PurePosixPath(p).with_suffix("").parts)
            if parts[-1]=="__init__":parts.pop()
            if parts:modules[".".join(parts)].append(p)
    edges={p:set() for p in docs}
    errors=[]
    for p in sorted(docs):
        if not p.endswith(".py"):continue
        try:root=ast.parse(docs[p])
        except (SyntaxError,ValueError,RecursionError):errors.append(p);continue
        package=list(PurePosixPath(p).parent.parts)
        for n in ast.walk(root):
            names=[]
            if isinstance(n,ast.Import):names=[a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom):
                if n.level:
                    if n.level>len(package):continue
                    prefix=package[:len(package)-n.level+1]
                else:prefix=[]
                base=".".join(prefix+([n.module] if n.module else []))
                names=[base]+[".".join(filter(None,[base,a.name])) for a in n.names if a.name!="*"]
            for name in names:
                candidates=modules.get(name,[])
                if len(candidates)==1 and candidates[0]!=p:edges[p].add(candidates[0])
    return edges,errors

def graph_rank(query,docs,edges,iterations=30,damping=.85):
    if not docs:return []
    if set(edges)!=set(docs) or any(not set(v)<=set(docs) for v in edges.values()):raise ValueError("invalid graph")
    if not 0<damping<1 or iterations<1:raise ValueError("invalid diffusion")
    paths=sorted(docs)
    lexical=rank(query,docs,"bm25",len(docs))
    weights={p:1/(i+1) for i,p in enumerate(lexical)}
    z=sum(weights.values());prior={p:weights[p]/z for p in paths}
    score=prior.copy()
    for _ in range(iterations):
        dangling=sum(score[p] for p in paths if not edges[p])
        nxt={p:((1-damping)+damping*dangling)*prior[p] for p in paths}
        for p in paths:
            if edges[p]:
                for target in sorted(edges[p]):nxt[target]+=damping*score[p]/len(edges[p])
        score=nxt
    return sorted(paths,key=lambda p:(-score[p],p))

def fuse(rankings,docs):
    scores={p:0. for p in docs}
    if not rankings:raise ValueError("no rankings")
    for r in rankings:
        if len(r)!=len(docs) or set(r)!=set(docs):raise ValueError("ranking coverage mismatch")
        for i,p in enumerate(r,1):scores[p]+=1/(60+i)
    return sorted(docs,key=lambda p:(-scores[p],p))

def budget(ranking,docs,max_files,max_bytes):
    if type(max_files) is not int or type(max_bytes) is not int or min(max_files,max_bytes)<0:raise ValueError("invalid budget")
    if len(set(ranking))!=len(ranking) or not set(ranking)<=set(docs):raise ValueError("invalid ranking")
    selected=[];used=0
    for p in ranking:
        if len(selected)>=max_files:break
        # JSON serialization includes paths and framing; count exact UTF-8 bytes.
        import json
        candidate=selected+[p]
        raw=json.dumps([{"path":x,"content":docs[x]} for x in candidate],ensure_ascii=False,separators=(",",":")).encode()
        if len(raw)<=max_bytes:selected=candidate;used=len(raw)
    return {"paths":selected,"bytes":used}

def compare(query,docs,query_vector,vectors,max_files,max_bytes):
    edges,errors=import_graph(docs)
    rankings={m:rank(query,docs,m,len(docs)) for m in ("random","tfidf","bm25","rrf")}
    rankings["dense"]=dense(query_vector,vectors,docs)
    rankings["graph"]=graph_rank(query,docs,edges)
    rankings["hybrid"]=fuse([rankings[m] for m in ("bm25","dense","graph")],docs)
    return {"methods":{m:budget(r,docs,max_files,max_bytes) for m,r in rankings.items()},
            "graph_parse_errors":errors,"graph_edges":sum(map(len,edges.values()))}
