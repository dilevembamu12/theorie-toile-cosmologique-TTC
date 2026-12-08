"""D09: exact shared-blob evidence; no annotations or patches."""
import collections, hashlib, json, subprocess

MUI=frozenset(("mui/material","mui/material-ui"))

def source_entries(raw, ext, exclude):
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        meta,name=entry.split(b"\t",1)
        mode,kind,oid=meta.decode().split()
        path=name.decode("utf-8","surrogateescape")
        low=path.lower()
        if kind=="blob" and mode in ("100644","100755") and not exclude.intersection(low.split("/")) and low.rsplit(".",1)[-1] in ext:
            yield oid,path

def select_targets(blobs):
    targets=collections.defaultdict(set)
    pairs=[]
    names=sorted(blobs)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            shared=blobs[a]&blobs[b]
            if not shared:
                continue
            deferred=frozenset((a,b))==MUI
            pairs.append(dict(a=a,b=b,count=len(shared),deferred=deferred,oids=[] if deferred else sorted(shared)))
            if not deferred:
                targets[a].update(shared)
                targets[b].update(shared)
    return targets,pairs

def blob_size(path,remote,oid,git):
    try:
        return int(git(path,"cat-file","-s",oid)),None
    except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
        try:
            git(path,"fetch","--quiet","--no-tags","--filter=blob:none",remote,oid)
            return int(git(path,"cat-file","-s",oid)),None
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as e:
            return None,str(e)[:500]

def export_evidence(out,cache,results,blobs,git,ext,exclude):
    targets,pairs=select_targets(blobs)
    counts=collections.Counter()
    sizes={}
    with (out/"shared-occurrences.jsonl").open("w",encoding="utf-8") as f:
        for repo in sorted(targets):
            path=cache/hashlib.sha256(repo.encode()).hexdigest()
            for row in results[repo]:
                if row["status"]!="ok":
                    continue
                for oid,name in source_entries(git(path,"ls-tree","-r","-z",row["commit"]),ext,exclude):
                    if oid not in targets[repo]:
                        continue
                    if oid not in sizes:
                        sizes[oid]=blob_size(path,row["resolved_remote"],oid,git)
                    size,error=sizes[oid]
                    counts[(repo,oid)]+=1
                    record=dict(repo=repo,oid=oid,path=name,commit=row["commit"],instance_id=row["instance_id"],size_bytes=size)
                    f.write(json.dumps(record,sort_keys=True)+"\n")
    missing=[dict(repo=r,oid=o) for r in sorted(targets) for o in sorted(targets[r]) if not counts[r,o]]
    report=dict(status="evidence_only_not_qualified",positive_pairs=len(pairs),deferred_pairs=sum(p["deferred"] for p in pairs),target_repository_blob_pairs=sum(map(len,targets.values())),missing_occurrences=missing,occurrences=sum(counts.values()),unique_blobs=len(sizes),sizes_unavailable=sum(v[0] is None for v in sizes.values()),size_errors={k:v[1] for k,v in sizes.items() if v[0] is None},limitations=["MUI internal pair deliberately deferred because already established; other MUI overlaps included","exact matches only","size is not a risk classification","no gold or patch access"])
    (out/"shared-pairs.json").write_text(json.dumps(pairs,sort_keys=True,indent=2)+"\n")
    (out/"shared-summary.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    if missing or report["sizes_unavailable"]:
        raise SystemExit(3)
