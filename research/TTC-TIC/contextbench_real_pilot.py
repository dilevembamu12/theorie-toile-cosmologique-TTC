"""D13 preregistered bounded pilot; metadata and base snapshots only."""
import argparse, collections, hashlib, itertools, json, os, subprocess, tempfile
from pathlib import Path
from contextbench_lexical_pilot import tokens, shingles, compare
from contextbench_snapshot_audit import ALIASES, EXT, EXCLUDE
from contextbench_shared_evidence import source_entries

SOURCE="35419d840515fa73d9ea9665f29a3c286924edc12bad2738b800269144629a3a"
SEED="TTC-TIC-D13-v1"
FAMILIES=[["mui/material","mui/material-ui"],["microsoft/vscode","coder/code-server"],["tokio-rs/tokio","tokio-rs/tracing","tokio-rs/bytes"],["sharkdp/bat","sharkdp/fd"]]
def rank(s):
    return hashlib.sha256((SEED+"|"+s).encode()).hexdigest()
def git(p,*args):
    return subprocess.check_output(["git","-C",str(p),*args],stderr=subprocess.PIPE,timeout=240,env=dict(os.environ,GIT_TERMINAL_PROMPT="0"))
def remote(repo):
    return "https://github.com/"+ALIASES.get(repo,repo)+".git"
def fetch(p,repo,sha,depth,ref):
    git(p,"fetch","--quiet","--no-tags","--filter=blob:none","--depth="+str(depth),remote(repo),sha+":"+ref)
    if git(p,"rev-parse",ref).decode().strip()!=sha: raise ValueError("SHA mismatch")
def init(p):
    p.mkdir();git(p,"init","--bare","--quiet")
def sample(rows):
    by=collections.defaultdict(list)
    for r in rows:
        if r["language"].lower()=="python": by[r["repo"].lower()].append(r)
    return {repo:min(rs,key=lambda r:rank(r["instance_id"])) for repo,rs in sorted(by.items())}
def lexical(rows,root):
    files=[];coverage=[];features={}
    for i,(repo,r) in enumerate(sample(rows).items()):
        p=root/("python-"+str(i));init(p);sha=r["base_commit"]
        record=dict(repo=repo,instance_id=r["instance_id"],commit=sha,eligible=0,selected=0,accepted=0,errors=[])
        try:
            # Configure a promisor remote for lazy blob reads.
            git(p,"remote","add","origin",remote(repo))
            git(p,"config","remote.origin.promisor","true")
            git(p,"config","remote.origin.partialclonefilter","blob:none")
            git(p,"fetch","--quiet","--no-tags","--filter=blob:none","--depth=1","origin",sha+":refs/heads/audit")
            if git(p,"rev-parse","refs/heads/audit").decode().strip()!=sha: raise ValueError("SHA mismatch")
            entries=list(source_entries(git(p,"ls-tree","-r","-z",sha),{"py"},EXCLUDE))
            record["eligible"]=len(entries)
            # Fixed 8 path sample, no replacement after rejection.
            selected=sorted(entries,key=lambda x:rank(repo+"|"+x[1]))[:8]
            record["selected"]=len(selected)
            for oid,path in selected:
                try:
                    size=int(git(p,"cat-file","-s",oid))
                    if size>131072: raise ValueError("over 128 KiB")
                    raw=git(p,"cat-file","blob",oid)
                    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=oid: raise ValueError("blob hash mismatch")
                    import tokenize,io
                    encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
                    seq=tokens(raw.decode(encoding),True)
                    if len(seq)<50 or len(seq)>20000: raise ValueError("outside 50..20000 tokens")
                    key=len(files);files.append(dict(repo=repo,commit=sha,path=path,oid=oid,tokens=len(seq),size=size))
                    features[key]=seq;record["accepted"]+=1
                except Exception as e: record["errors"].append(dict(path=path,reason=str(e)[:300]))
        except Exception as e: record["errors"].append(dict(reason=str(e)[:300]))
        coverage.append(record)
    matches=[];total=0
    sets={i:shingles(t,10) for i,t in features.items()}
    for a,b in itertools.combinations(features,2):
        if files[a]["repo"]==files[b]["repo"]:continue
        total+=1;x,y=sets[a],sets[b];n=len(x&y);j=n/len(x|y);c=n/min(len(x),len(y))
        if j>=.70 or c>=.90:matches.append(dict(a=a,b=b,jaccard=j,containment=c,exact=files[a]["oid"]==files[b]["oid"]))
    return dict(files=files,coverage=coverage,pairs_compared=total,candidates=matches,primary_threshold=.85,exploratory_threshold=.70,containment_threshold=.90,limitations=["one snapshot per Python repository; eight sampled paths; whole-file only; not partition-specific","no independent labels for real matches; no population sensitivity estimate"])
def ancestry(rows,root):
    by=collections.defaultdict(list)
    for r in rows:by[r["repo"].lower()].append(r)
    out=[]
    for i,family in enumerate(FAMILIES):
        for j,(a,b) in enumerate(itertools.combinations(family,2)):
            p=root/("history-%d-%d"%(i,j));init(p)
            result=dict(a=a,b=b,depth=100,status="not_tested")
            try:
                ra=min(by[a],key=lambda r:rank(r["instance_id"]));rb=min(by[b],key=lambda r:rank(r["instance_id"]))
                result.update(commit_a=ra["base_commit"],commit_b=rb["base_commit"])
                fetch(p,a,ra["base_commit"],100,"refs/heads/a")
                fetch(p,b,rb["base_commit"],100,"refs/heads/b")
                x=set(git(p,"rev-list","refs/heads/a").decode().split());y=set(git(p,"rev-list","refs/heads/b").decode().split())
                shared=sorted(x&y);result.update(status="shared_ancestor_observed" if shared else "inconclusive_no_shared_commit_in_bounded_history",shared_commits=shared,visible_a=len(x),visible_b=len(y))
            except Exception as e:result.update(status="error",error=str(e)[:500])
            out.append(result)
    return out
def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    raw=a.input.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE:raise ValueError("source digest mismatch")
    rows=json.loads(raw);a.out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        lex=lexical(rows,root)
        (a.out/"lexical.json").write_text(json.dumps(lex,sort_keys=True,indent=2)+"\n")
        hist=ancestry(rows,root)
        (a.out/"ancestry.json").write_text(json.dumps(hist,sort_keys=True,indent=2)+"\n")
    print("accepted",len(lex["files"]),"pairs",lex["pairs_compared"],"candidates",len(lex["candidates"]),"history pairs",len(hist))
    if any(r["accepted"]==0 for r in lex["coverage"]) or any(r["status"]=="error" for r in hist):raise SystemExit(2)
if __name__=="__main__":main()
