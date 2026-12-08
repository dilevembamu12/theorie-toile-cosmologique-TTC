"""Reconstruct D02 exactly from pinned metadata and frozen family assignment."""
import argparse, collections, hashlib, json, zipfile
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument("--inventory",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    s=json.loads((Path(__file__).parent/"evidence/R09-A03/D15-frozen-reference.json").read_text())
    with zipfile.ZipFile(a.inventory) as z:
        raw=z.read("default.json");verified=json.loads(z.read("contextbench_verified.json"))
    if sha(raw)!=s["source_sha256"]:raise ValueError("source digest mismatch")
    rows=json.loads(raw);by={r["instance_id"]:r for r in rows};vids={v["instance_id"] for v in verified}
    if len(rows)!=1136 or len(by)!=1136 or len(verified)!=500 or len(vids)!=500 or any(by.get(v["instance_id"])!=v for v in verified):raise ValueError("inventory mismatch")
    rules=s["group_rules"];lookup={r:min(g) for g in rules for r in g};buckets=collections.defaultdict(list)
    for r in rows:buckets[lookup.get(r["repo"].lower(),r["repo"].lower())].append(r)
    assignment=s["assignment"]
    if set(buckets)!=set(assignment) or len(buckets)!=61:raise ValueError("family mismatch")
    out=[];metrics={}
    for split,n in (("development",284),("validation",284),("pilot",227),("confirmatory",341)):
        gs=sorted(g for g in buckets if assignment[g]==split);rr=[r for g in gs for r in buckets[g]];ns=len(rr)
        h=sum(len(buckets[g])**2 for g in gs)/ns**2;m=max(len(buckets[g]) for g in gs)/ns
        if ns!=n or h>.2 or m>.4:raise ValueError("constraint failure")
        metrics[split]=dict(missions=ns,families=len(gs),hhi=h,effective_families=1/h,max_share=m,dominant_family=max(gs,key=lambda g:len(buckets[g])),languages=dict(collections.Counter(r["language"] for r in rr)),verified=sum(r["instance_id"] in vids for r in rr))
        for g in gs:out.extend(dict(instance_id=r["instance_id"],repo=r["repo"],group=g,partition=split) for r in buckets[g])
    c=metrics["confirmatory"]
    if c["families"]<20 or c["hhi"]>.18 or len(c["languages"])!=8 or min(c["languages"].values())<10:raise ValueError("confirmatory constraints")
    result=dict(status="feasible_candidate_not_locked",source_sha256=s["source_sha256"],group_rules=rules,assignment=assignment,metrics=metrics,rows=sorted(out,key=lambda r:r["instance_id"]),solver=s["solver"])
    data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    if sha(data)!=s["expected_manifest_sha256"]:raise ValueError("reconstruction digest mismatch: "+sha(data))
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_bytes(data);print(sha(data))
if __name__=="__main__":main()
