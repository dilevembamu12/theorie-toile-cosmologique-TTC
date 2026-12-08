"""A05.03 deterministic file-level baseline prototypes, no reference labels."""
import collections,hashlib,math,re
def tokens(text):
    return re.findall(r"[a-z0-9]+",re.sub(r"([a-z0-9])([A-Z])",r"\1 \2",text).lower())
def rank(query,docs,method,k,seed="a05-v1"):
    if type(k) is not int or k<0:raise ValueError("invalid budget")
    if method not in ("random","tfidf","bm25","rrf"):raise ValueError("unknown baseline")
    if not docs or k==0:return []
    paths=sorted(docs)
    counts={p:collections.Counter(tokens(p+" "+docs[p])) for p in paths}
    q=collections.Counter(tokens(query));n=len(paths)
    df=collections.Counter(t for c in counts.values() for t in c)
    lengths={p:sum(c.values()) for p,c in counts.items()}
    avg=sum(lengths.values())/n or 1
    def tfidf(c):
        return {t:(1+math.log(v))*(1+math.log((n+1)/(df[t]+1))) for t,v in c.items()}
    qw=tfidf(q);qn=math.sqrt(sum(v*v for v in qw.values()))
    def cosine(p):
        d=tfidf(counts[p]);dn=math.sqrt(sum(v*v for v in d.values()))
        return sum(v*d.get(t,0) for t,v in qw.items())/(qn*dn) if qn and dn else 0
    def bm25(p):
        c=counts[p];norm=1.2*(.25+.75*lengths[p]/avg)
        return sum(math.log(1+(n-df[t]+.5)/(df[t]+.5))*c[t]*2.2/(c[t]+norm) for t in q if c[t])
    def ordered(score):return sorted(paths,key=lambda p:(-score(p),p))
    if method=="random":r=sorted(paths,key=lambda p:(hashlib.sha256((seed+"\0"+p).encode()).hexdigest(),p))
    elif method=="tfidf":r=ordered(cosine)
    elif method=="bm25":r=ordered(bm25)
    else:
        scores=collections.defaultdict(float)
        for ranking in (ordered(cosine),ordered(bm25)):
            for i,p in enumerate(ranking,1):scores[p]+=1/(60+i)
        r=ordered(scores.__getitem__)
    return r[:k]
