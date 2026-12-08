"""D12 bounded lexical clone pilot. Python only; no annotations, no gold.
Scores are candidate signals, not evidence of shared provenance."""
import argparse, io, itertools, json, keyword, tokenize
from pathlib import Path

KS=(5,10,15)
MIN_TOKENS=50
THRESHOLDS=(0.70,0.85,0.90)

def tokens(source, rename=False):
    out=[]
    names={}
    for t in tokenize.generate_tokens(io.StringIO(source).readline):
        if t.type in (tokenize.ENCODING, tokenize.ENDMARKER, tokenize.COMMENT, tokenize.NL):
            continue
        if t.type in (tokenize.INDENT,tokenize.DEDENT,tokenize.NEWLINE):
            out.append(tokenize.tok_name[t.type])
        elif t.type==tokenize.NAME and rename and not keyword.iskeyword(t.string):
            out.append(names.setdefault(t.string, "ID"+str(len(names))))
        elif t.type==tokenize.ERRORTOKEN:
            raise ValueError("invalid token")
        else:
            out.append(t.string)
    return out

def shingles(seq,k):
    if k<1: raise ValueError("k must be positive")
    return {tuple(seq[i:i+k]) for i in range(len(seq)-k+1)}

def compare(a,b,k):
    if min(len(a),len(b))<MIN_TOKENS:
        return {"status":"too_short","jaccard":None,"containment":None}
    x,y=shingles(a,k),shingles(b,k)
    if not x or not y:
        return {"status":"empty","jaccard":None,"containment":None}
    n=len(x&y)
    return {"status":"ok","jaccard":n/len(x|y),"containment":n/min(len(x),len(y))}

BASE="""def accumulate(values):
    total = 0
    count = 0
    for value in values:
        if value > 0:
            total += value
            count += 1
        else:
            total -= 1
    if count == 0:
        return 0
    mean = total / count
    return mean * 2 + count
"""
OTHER="""def serialize(records):
    result = {}
    for item in records:
        key = str(item[0])
        if key not in result:
            result[key] = []
        result[key].append(item[1:])
    for key in sorted(result):
        result[key] = tuple(result[key])
    return list(result.items())
"""
def cases():
    renamed=BASE
    for a,b in (("accumulate","measure"),("values","entries"),("total","amount"),("count","number"),("value","entry"),("mean","average")):
        renamed=renamed.replace(a,b)
    return [("identical",True,BASE,BASE),("comments",True,BASE,"# header\n"+BASE.replace("    count = 0","    count = 0 # counter")),
            ("rename",True,BASE,renamed),("edited",True,BASE,BASE.replace("mean * 2","mean * 3")),
            ("unrelated",False,BASE,OTHER),("short",None,"x=1","x=1")]

def calibrate():
    rows=[]
    for name,label,a,b in cases():
        for mode,k in itertools.product(("literal","rename"),KS):
            r=compare(tokens(a,mode=="rename"),tokens(b,mode=="rename"),k)
            rows.append(dict(case=name,expected=label,mode=mode,k=k,**r))
    metrics=[]
    for mode,k,threshold in itertools.product(("literal","rename"),KS,THRESHOLDS):
        rs=[r for r in rows if r["mode"]==mode and r["k"]==k and r["expected"] is not None and r["status"]=="ok"]
        tp=fp=tn=fn=0
        for r in rs:
            detected=r["jaccard"]>=threshold
            if detected and r["expected"]: tp+=1
            elif detected: fp+=1
            elif r["expected"]: fn+=1
            else: tn+=1
        metrics.append(dict(mode=mode,k=k,threshold=threshold,tp=tp,fp=fp,tn=tn,fn=fn))
    return dict(status="synthetic_controls_only",cases=rows,metrics=metrics,limitations=["Python only","whole-file sets; no window or fragment search","synthetic cases are not representative of ContextBench","identifier mapping is lexical, not scope aware","no AST, ancestry or semantics","no thresholds validated on real data"])

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(calibrate(),sort_keys=True,indent=2)+"\n")
if __name__=="__main__": main()
