"""Candidate grouped split: metadata only; no gold or patch input."""
import json, hashlib, collections, argparse
from pathlib import Path
GROUPS = [
 ["mui/material","mui/material-ui"],
 ["tokio-rs/tokio","tokio-rs/tracing","tokio-rs/bytes"],
 ["microsoft/vscode","coder/code-server"],
 ["sharkdp/bat","sharkdp/fd"],
]
SPLITS = {"development":.25,"validation":.25,"pilot":.20,"confirmatory":.30}
FIELDS={"instance_id","original_inst_id","repo","language","base_commit","source"}
def partition(rows):
    if any(set(r)!=FIELDS for r in rows): raise ValueError("metadata only")
    if len({r["instance_id"] for r in rows})!=len(rows): raise ValueError("duplicate ID")
    group={r.lower():min(g).lower() for g in GROUPS for r in g}
    buckets=collections.defaultdict(list)
    for r in rows: buckets[group.get(r["repo"].lower(),r["repo"].lower())].append(r)
    total=collections.Counter(r["language"] for r in rows)
    counts={s:collections.Counter() for s in SPLITS}
    assignment={}
    for g,items in sorted(buckets.items(),key=lambda p:(-len(p[1]),p[0])):
        c=collections.Counter(r["language"] for r in items)
        def score(s):
            f=SPLITS[s]
            old=counts[s]
            return sum(((old[l]+c[l]-f*n)**2-(old[l]-f*n)**2)/n**2 for l,n in total.items())+((sum(old.values())+len(items)-f*len(rows))**2-(sum(old.values())-f*len(rows))**2)/len(rows)**2
        s=min(SPLITS,key=score)
        assignment[g]=s
        counts[s].update(c)
    out=[dict(instance_id=r["instance_id"],repo=r["repo"],group=g,partition=assignment[g]) for g,items in buckets.items() for r in items]
    assert len(out)==len(rows)
    assert all(len({r["partition"] for r in out if r["group"]==g})==1 for g in buckets)
    return {"status":"candidate_not_locked","targets":SPLITS,"group_rules":GROUPS,"groups":len(buckets),"counts":{s:{"missions":sum(c.values()),"languages":dict(c),"groups":sum(v==s for v in assignment.values())} for s,c in counts.items()},"rows":sorted(out,key=lambda r:r["instance_id"])}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    raw=a.input.read_bytes();result=partition(json.loads(raw));result["input_sha256"]=hashlib.sha256(raw).hexdigest()
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
