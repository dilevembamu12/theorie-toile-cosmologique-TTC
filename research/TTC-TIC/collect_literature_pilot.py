"""Bounded bibliographic pilot; raw responses retained, never claims exhaustive review."""
import datetime as dt
import hashlib
import json
import os
import pathlib
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

OUT=pathlib.Path("tic-literature-evidence")
OUT.mkdir(exist_ok=True)
QUERIES={
 "Q1":"reactive multi context systems",
 "Q2":"cellular sheaf diffusion",
 "Q3":"multi agent synchronization",
 "Q4":"invariant confluence distributed systems",
 "Q5":"paraconsistent logic active inference",
 "Q6":"coding agent context retrieval",
 "Q7":"contextual intelligence mathematical theory",
}
CUTOFF="2026-12-06"
N=20
manifest={"scope":"bounded first-page pilot; search phrases do not implement complete protocol Boolean queries","cutoff":CUTOFF,"page_size":N,"requests":[]}
records=[]
def collect(index,qid,query):
    if index=="crossref":
        base="https://api.crossref.org/works"
        params={"query.bibliographic":query,"rows":N,"filter":"until-pub-date:"+CUTOFF}
    elif index=="openalex":
        base="https://api.openalex.org/works"
        params={"search":query,"per_page":N,"filter":"to_publication_date:"+CUTOFF}
    else:
        base="https://export.arxiv.org/api/query"
        params={"search_query":'all:"'+query+'" AND submittedDate:[199101010000 TO 202612062359]',"start":0,"max_results":N}
    url=base+"?"+urllib.parse.urlencode(params)
    entry={"index":index,"family":qid,"url":url,"utc":dt.datetime.now(dt.timezone.utc).isoformat()}
    manifest["requests"].append(entry)
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"TTC-TIC-bibliography-pilot/0.1"})
        with urllib.request.urlopen(req,timeout=30) as response:
            raw=response.read()
            entry["http_status"]=response.status
        name=f"{index}-{qid}."+("xml" if index=="arxiv" else "json")
        (OUT/name).write_bytes(raw)
        entry.update(raw=name,sha256=hashlib.sha256(raw).hexdigest())
        if index=="crossref":
            m=json.loads(raw)["message"]
            entry["reported_total"]=m["total-results"]
            data=[{"title":(r.get("title") or [""])[0],"doi":r.get("DOI"),"id":r.get("URL")} for r in m["items"]]
        elif index=="openalex":
            m=json.loads(raw)
            entry["reported_total"]=m["meta"]["count"]
            data=[{"title":r.get("display_name"),"doi":r.get("doi"),"id":r.get("id")} for r in m["results"]]
        else:
            root=ET.fromstring(raw)
            ns={"a":"http://www.w3.org/2005/Atom","o":"http://a9.com/-/spec/opensearch/1.1/","x":"http://arxiv.org/schemas/atom"}
            entry["reported_total"]=int(root.findtext("o:totalResults",default="0",namespaces=ns))
            data=[{"title":r.findtext("a:title",namespaces=ns),"doi":r.findtext("x:doi",namespaces=ns),"id":r.findtext("a:id",namespaces=ns)} for r in root.findall("a:entry",ns)]
        entry.update(status="ok",returned=len(data))
        records.extend(dict(r,index=index,family=qid) for r in data)
    except Exception as exc:
        entry.update(status="failed",error=type(exc).__name__+": "+str(exc))
    finally:
        time.sleep(3.2)

def main():
    for index in ("crossref","openalex","arxiv"):
        for qid,query in QUERIES.items():
            collect(index,qid,query)
    groups={}
    for r in records:
        doi=(r.get("doi") or "").strip().lower().removeprefix("https://doi.org/")
        # Conservative exact identifiers only; title/version reconciliation pending.
        key="doi:"+doi if doi else r.get("id") or f"unidentified:{len(groups)}"
        groups.setdefault(key,[]).append(r)
    manifest.update(returned_records=len(records),identifier_groups=len(groups),successful_requests=sum(r["status"]=="ok" for r in manifest["requests"]),systematic_indexes_completed=0)
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    (OUT/"identifier-groups.json").write_text(json.dumps(groups,indent=2),encoding="utf-8")
    print(json.dumps(manifest,indent=2))
    if manifest["successful_requests"]!=len(manifest["requests"]):
        raise SystemExit(1)
if __name__=="__main__":
    main()
