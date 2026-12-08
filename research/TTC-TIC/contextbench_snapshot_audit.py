"""D05: metadata-only snapshot audit; never read gold or patches."""
import argparse, collections, concurrent.futures, hashlib, json, os, re, subprocess
from pathlib import Path

ALIASES={"mui/material":"mui/material-ui","anuraghazra/github":"anuraghazra/github-readme-stats","zeromicro/go":"zeromicro/go-zero","facebook/zstd":"facebook/zstd"}
EXT=set("c h cc cpp hpp cxx go java js jsx ts tsx py rs mjs cjs".split())
EXCLUDE=set("vendor vendors node_modules third_party third-party external dist build generated target".split())
def git(path,*args):
    return subprocess.check_output(["git","-C",str(path),*args],stderr=subprocess.PIPE,timeout=180)
def write(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def audit(repo,rows,root):
    path=root/hashlib.sha256(repo.encode()).hexdigest()
    path.mkdir()
    git(path,"init","--bare","--quiet")
    remote="https://github.com/"+ALIASES.get(repo,repo)+".git"
    results=[]; hashes=set()
    for row in rows:
        sha=row["base_commit"]
        try:
            candidates = [remote] if repo != "fasterxml/jackson" else ["https://github.com/FasterXML/"+n+".git" for n in ("jackson-databind","jackson-core","jackson-annotations","jackson-dataformat-xml","jackson-dataformats-text","jackson-dataformats-binary","jackson-datatype-jsr310","jackson-modules-java8","jackson")]
            failures=[]
            for candidate in candidates:
                try:
                    git(path,"fetch","--quiet","--depth=1","--filter=blob:none","--no-tags",candidate,sha)
                    break
                except subprocess.CalledProcessError as e:
                    failures.append(candidate+": "+e.stderr.decode("utf-8","replace")[-500:])
            else:
                raise RuntimeError("; ".join(failures))
            actual=git(path,"rev-parse",sha+"^{commit}").decode().strip()
            if actual!=sha: raise ValueError("commit mismatch")
            tree=git(path,"rev-parse",sha+"^{tree}").decode().strip()
            blobs=set()
            for entry in git(path,"ls-tree","-r","-z",sha).split(b"\0"):
                if not entry: continue
                meta,name=entry.split(b"\t",1)
                mode,kind,oid=meta.decode().split()
                p=name.decode("utf-8","surrogateescape").lower()
                if kind=="blob" and mode in ("100644","100755") and not EXCLUDE.intersection(p.split("/")) and p.rsplit(".",1)[-1] in EXT:
                    blobs.add(oid)
            hashes.update(blobs)
            results.append({"instance_id":row["instance_id"],"commit":sha,"tree":tree,"resolved_remote":candidate,"blobs":len(blobs),"status":"ok" if blobs else "empty"})
        except Exception as e:
            results.append({"instance_id":row["instance_id"],"commit":sha,"status":"error","error":str(e)[:500]})
    return repo,results,hashes
def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--cache",type=Path,required=True);p.add_argument("--workers",type=int,default=4);a=p.parse_args()
    raw=a.input.read_bytes()
    if hashlib.sha256(raw).hexdigest()!="35419d840515fa73d9ea9665f29a3c286924edc12bad2738b800269144629a3a": raise ValueError("source hash mismatch")
    rows=json.loads(raw); groups=collections.defaultdict(list)
    if len(rows)!=1136 or len({r["instance_id"] for r in rows})!=1136: raise ValueError("inventory mismatch")
    for r in rows:
        if set(r)!={"instance_id","original_inst_id","repo","language","base_commit","source"} or not re.fullmatch("[0-9a-f]{40}",r["base_commit"]) or not re.fullmatch("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",r["repo"]): raise ValueError("invalid metadata")
        groups[r["repo"].lower()].append(r)
    a.out.mkdir(parents=True,exist_ok=True);a.cache.mkdir(parents=True,exist_ok=False)
    results={};blobs={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
        futures=[pool.submit(audit,n,rs,a.cache) for n,rs in sorted(groups.items())]
        for future in concurrent.futures.as_completed(futures):
            n,rs,hs=future.result();results[n]=rs;blobs[n]=hs
            write(a.out/"snapshots.json",results)
            print(n,len(rs),sum(r["status"]=="ok" for r in rs),flush=True)
    pairs=[]
    for i,n in enumerate(sorted(blobs)):
        for m in sorted(blobs)[i+1:]:
            x,y=blobs[n],blobs[m]; common=len(x&y)
            complete=all(r["status"]=="ok" for r in results[n]+results[m])
            pairs.append(dict(a=n,b=m,common=common,jaccard=common/len(x|y) if x|y else None,containment=common/min(len(x),len(y)) if x and y else None,complete=complete))
    write(a.out/"pairs.json",pairs)
    ok=sum(r["status"]=="ok" for rs in results.values() for r in rs)
    write(a.out/"summary.json",dict(status="audit_only_not_locked",snapshots_ok=ok,snapshots_expected=len(rows),pairs=len(pairs),complete_pairs=sum(p["complete"] for p in pairs),limitations=["union of exact source blob hashes by repository","shallow fetch does not establish ancestry","no syntax or semantic clone detection","no partition assignment applied"]))
    if ok!=len(rows): raise SystemExit(2)
if __name__=="__main__": main()
