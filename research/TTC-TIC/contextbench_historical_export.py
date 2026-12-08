"""A05.02 trusted historical source export, no task text or gold."""
import argparse, hashlib, json, os, re, subprocess, tempfile
from pathlib import Path, PurePosixPath

def git(root,*args):
    return subprocess.check_output(["git","-C",str(root),*args],stderr=subprocess.PIPE,timeout=240,env={**os.environ,"GIT_TERMINAL_PROMPT":"0","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null"})

def export(root,commit,out):
    if not re.fullmatch(r"[0-9a-f]{40}",commit):raise ValueError("invalid commit")
    if git(root,"rev-parse",commit+"^{commit}").decode().strip()!=commit:raise ValueError("commit mismatch")
    entries=git(root,"ls-tree","-r","-z",commit).split(b"\0")
    manifest=[]
    out.mkdir(parents=True,exist_ok=False)
    for entry in entries:
        if not entry:continue
        meta,rawpath=entry.split(b"\t",1)
        mode,kind,oid=meta.decode().split()
        path=rawpath.decode("utf-8","strict")
        p=PurePosixPath(path)
        if p.is_absolute() or any(x in ("",".","..",".git") for x in path.split("/")) or "\\" in path:raise ValueError("unsafe path")
        if mode not in ("100644","100755") or kind!="blob":
            manifest.append({"path":path,"mode":mode,"oid":oid,"status":"excluded_special_entry"})
            continue
        data=git(root,"cat-file","blob",oid)
        if hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()!=oid:raise ValueError("blob mismatch")
        target=out.joinpath(*p.parts);target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as f:f.write(data)
        target.chmod(0o444)
        manifest.append({"path":path,"mode":mode,"oid":oid,"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),"status":"exported"})
    return {"commit":commit,"tree":git(root,"rev-parse",commit+"^{tree}").decode().strip(),"entries":manifest}

def main():
    p=argparse.ArgumentParser();p.add_argument("--repo",required=True);p.add_argument("--commit",required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",a.repo) or any(x in (".","..") for x in a.repo.split("/")) or not re.fullmatch(r"[0-9a-f]{40}",a.commit):raise ValueError("invalid repository or commit")
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);git(root,"init","--bare","--quiet")
        git(root,"fetch","--no-tags","--depth=1","https://github.com/"+a.repo+".git",a.commit)
        result=export(root,a.commit,a.out/"source")
        result["repo"]=a.repo
        (a.out/"manifest.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
if __name__=="__main__":main()
