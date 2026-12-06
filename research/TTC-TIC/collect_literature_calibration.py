"""R01.D.05 bounded calibration, not systematic screening."""
import datetime, hashlib, json, pathlib, re, time, unicodedata, urllib.parse, urllib.request, xml.etree.ElementTree as ET
OUT=pathlib.Path("tic-calibration")
OUT.mkdir(exist_ok=True)
N=20
CUTOFF="2026-12-06"
# Separate alternatives rather than forcing unrelated terms into one phrase.
TERMS={
"Q1":["reactive multi-context systems","managed multi-context systems","asynchronous multi-context systems"],
"Q2":["cellular sheaves","neural sheaf diffusion","discourse sheaves"],
"Q3":["multi-agent synchronization","networked multi-agent consensus"],
"Q4":["invariant confluence","coordination avoidance"],
"Q5a":["paraconsistent logic","belief revision"],
"Q5b":["multi-agent active inference","collective intelligence active inference"],
"Q6":["context retrieval coding agents","context engineering large language models"],
"Q7":["contextual intelligence","local models semantics"],
}
# Reference set previously identified, not a representative gold standard.
GOLD={
"Q1":["10.1016/j.artint.2017.11.007","1505.05367"],
"Q2":["2202.04579","10.1007/s41468-019-00038-7","10.1137/20M1341088"],
"Q3":["10.1109/TAC.2004.834113","10.1109/JPROC.2006.887293"],
"Q4":["10.14778/2735508.2735509","10.1145/3422648.3422651"],
"Q5a":["10.1016/j.jal.2004.07.013"],
"Q5b":["10.3390/e23070830"],
"Q6":["2507.13334","2602.05892","2602.08316"],
"Q7":["10.1016/S0004-3702(01)00064-9"],
}
def norm_doi(s):
 return (s or "").strip().lower().removeprefix("https://doi.org/").removeprefix("http://doi.org/")
def arxiv_id(s):
 s=(s or "").strip().lower()
 m=re.fullmatch(r"(?:https?://(?:export\.)?arxiv.org/abs/|10\.48550/arxiv\.|arxiv:)?(\d{4}\.\d{4,5})(?:v\d+)?",s)
 return m.group(1) if m else None
def ids(r):
 d=norm_doi(r.get("doi")); a=arxiv_id(d) or arxiv_id(r.get("id"))
 return set(([d] if d else [])+([a] if a else []))
def titlekey(s):
 return " ".join(re.findall(r"\w+",unicodedata.normalize("NFKC",s or "").casefold()))
def url_for(index,term,page):
 if index=="crossref":
  base="https://api.crossref.org/works"; p={"query.title":term,"rows":N,"offset":page*N,"filter":"until-pub-date:"+CUTOFF}
 elif index=="openalex":
  base="https://api.openalex.org/works"; p={"search":term,"per_page":N,"page":page+1,"filter":"to_publication_date:"+CUTOFF}
 else:
  base="https://export.arxiv.org/api/query"
  # Search title or abstract, allow each word separately; no forced long exact phrase.
  words=re.findall(r"[A-Za-z]+",term)
  q=" AND ".join("(ti:"+w+" OR abs:"+w+")" for w in words)
  p={"search_query":"("+q+") AND submittedDate:[199101010000 TO 202612062359]","start":page*N,"max_results":N}
 return base+"?"+urllib.parse.urlencode(p)
def parse(index,raw):
 if index=="crossref":
  m=json.loads(raw)["message"]
  return m["total-results"],[{"title":(r.get("title") or [""])[0],"doi":r.get("DOI"),"id":r.get("URL")} for r in m["items"]]
 if index=="openalex":
  m=json.loads(raw)
  return m["meta"]["count"],[{"title":r.get("display_name"),"doi":r.get("doi"),"id":r.get("id")} for r in m["results"]]
 root=ET.fromstring(raw); ns={"a":"http://www.w3.org/2005/Atom","o":"http://a9.com/-/spec/opensearch/1.1/","x":"http://arxiv.org/schemas/atom"}
 total=root.findtext("o:totalResults",namespaces=ns)
 if total is None: raise ValueError("missing arXiv totalResults")
 return int(total),[{"title":r.findtext("a:title",namespaces=ns),"doi":r.findtext("x:doi",namespaces=ns),"id":r.findtext("a:id",namespaces=ns)} for r in root.findall("a:entry",ns)]
def summarize(records, requests):
 # Union on shared normalized DOI/arXiv IDs; title matches are candidates only.
 parent=list(range(len(records)))
 def find(i):
  while parent[i]!=i:
   parent[i]=parent[parent[i]]; i=parent[i]
  return i
 seen={}
 for i,r in enumerate(records):
  for k in ids(r):
   if k in seen: parent[find(i)]=find(seen[k])
   else: seen[k]=i
 groups={}
 for i,r in enumerate(records): groups.setdefault(str(find(i)),[]).append(r)
 titles={}
 for k,rs in groups.items():
  for t in {titlekey(r["title"]) for r in rs}-{""}: titles.setdefault(t,[]).append(k)
 found={}
 for family,targets in GOLD.items():
  observed=set().union(*(ids(r) for r in records if r["family"]==family))
  found[family]={"found":[t for t in targets if t.lower() in observed],"missing":[t for t in targets if t.lower() not in observed]}
 return groups,{t:k for t,k in titles.items() if len(k)>1},found
def main():
 records=[]; requests=[]
 for index in ("crossref","openalex","arxiv"):
  for family,terms in TERMS.items():
   for variant,term in enumerate(terms):
    for page in range(2):
     url=url_for(index,term,page); e={"index":index,"family":family,"variant":variant,"page":page,"url":url,"utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}; requests.append(e)
     try:
      with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"TTC-TIC-calibration/0.2"}),timeout=20) as res:
       raw=res.read(); e["http"]=res.status
      name=f"{index}-{family}-{variant}-{page}.raw"; (OUT/name).write_bytes(raw); e.update(raw=name,sha256=hashlib.sha256(raw).hexdigest())
      total,rs=parse(index,raw); e.update(status="ok",total=total,returned=len(rs))
      records.extend(dict(r,index=index,family=family,variant=variant,page=page) for r in rs)
      if len(rs)<N or total<=(page+1)*N: break
     except Exception as ex:
      e.update(status="failed",error=str(ex)); break
     finally: time.sleep(3.2)
 groups,titles,found=summarize(records,requests)
 m={"scope":"two-page-per-variant calibration; not exhaustive","requests":requests,"records":len(records),"groups":len(groups),"known_reference_check":found,"precision":None,"precision_reason":"human screening not performed"}
 for name,obj in [("manifest.json",m),("groups.json",groups),("title-candidates.json",titles)]:
  (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps({k:v for k,v in m.items() if k!="requests"},indent=2))
 print("successful",sum(e["status"]=="ok" for e in requests),"attempted",len(requests))
 if not records: raise SystemExit(1)
if __name__=="__main__": main()
