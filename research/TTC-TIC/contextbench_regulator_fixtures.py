"""F6C synthetic fixtures. Public observations and private evaluation labels.
No real ContextBench access; no claim of independent statistical samples."""
import random,json,hashlib,argparse
from pathlib import Path
from contextbench_embedding_calibration import serialize

FAMILIES=("lexical","semantic","distractors","complementarity","misleading_edges","versions","missing","budget","periodic")
SPLITS={"development":(100000,8),"calibration":(200000,24),"evaluation":(300000,48)}
TOPICS=[
("invoice tax total","compute invoice tax total","calculate levy on billed purchases","invoice tax total example documentation"),
("stock transfer quantity","transfer stock quantity","move inventory units between warehouses","stock transfer quantity marketing"),
("payment refund balance","payment refund balance","reverse settlement and update outstanding amount","payment refund balance glossary"),
("user permission role","user permission role","authorize account privileges by access group","user permission role tutorial"),
("recipe production cost","recipe production cost","assemble ingredients and calculate manufacturing expense","recipe production cost advertisement"),
("delivery route distance","delivery route distance","calculate journey length for shipment dispatch","delivery route distance FAQ")]
NOISE=["garden soil moisture","render chart colors","parse socket address","format calendar date","resize image pixels","compress archive bytes"]
def generate(split,family,index):
    if split not in SPLITS or family not in FAMILIES:raise ValueError("unknown split/family")
    offset,count=SPLITS[split]
    if type(index) is not int or not 0<=index<count:raise ValueError("index")
    seed=offset+1000*FAMILIES.index(family)+index
    rng=random.Random(seed)
    query,lex,semantic,decoy=rng.choice(TOPICS)
    n=rng.randint(8,12);g=rng.randint(1,4)
    if family=="complementarity":g=max(2,g)
    paths=[f"module_{i:02d}.txt" for i in range(n)]
    gold=sorted(rng.sample(paths,g));other=sorted(set(paths)-set(gold))
    docs={}
    for i,p in enumerate(gold):
        if family in ("semantic","distractors"):body=semantic
        elif family=="complementarity":body=query.split()[i%len(query.split())]+" "+semantic.split()[i%len(semantic.split())]+" implementation fragment"
        else:body=lex
        docs[p]=body+"\n"+rng.choice(["validate input","return result","update record","check invariant"])
    for p in other:
        body=decoy if family=="distractors" or (family in ("semantic","misleading_edges") and rng.random()<.6) else rng.choice(NOISE)
        docs[p]=body+"\n"+rng.choice(["reference notes","example only","unrelated routine"])
    # Vary lengths independently of relevance.
    for p in paths:docs[p]+="\n"+"detail "*rng.randint(0,8)
    docs={p:docs[p] for p in paths}
    deps={p:[] for p in paths}
    if family=="complementarity":
        for a,b in zip(gold,gold[1:]):deps[a].append(b)
    elif family=="misleading_edges":
        for p in gold:deps[p]=rng.sample(other,min(2,len(other)))
        for p in other:deps[p]=rng.sample([q for q in paths if q!=p],2)
    else:
        for p in paths:
            if rng.random()<.35:deps[p]=[rng.choice([q for q in paths if q!=p])]
    versions={p:"v1" for p in paths}
    if family=="versions":
        for p in other[:2]:versions[p]="v2";docs[p]=lex+"\nlegacy implementation"
    if family=="missing":
        for p in rng.sample(paths,3):deps.pop(p)
        for p in other[:2]:versions.pop(p)
    required=[]
    if family=="complementarity" and index%3==0:required=[gold[0]]
    cap=rng.randint(2,5)
    budget=rng.choice([160,240,320,420]) if family=="budget" else rng.choice([300,450,600])
    periodic=family=="periodic"
    windows={p:sorted(rng.sample(range(4),rng.randint(1,3))) for p in paths} if periodic else None
    public={"id":f"{split}-{family}-{index:03d}","query":query,"docs":docs,"deps":deps,"version":"v1","versions":versions,
            "required":required,"max_files":cap,"max_bytes":budget,"horizon":8,
            "cycle":{"identity":"fixture-service-window","period":4,"origin":0,"version":"v1"} if periodic else None,"windows":windows}
    private={"id":public["id"],"gold":gold,"family":family,"split":split,"seed":seed}
    return public,private

def canonical(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
def digest(obj):return hashlib.sha256(canonical(obj)).hexdigest()
def audit():
    rows=[];ids=set();seeds=set();seen={}
    for split,(_,count) in SPLITS.items():
        for family in FAMILIES:
            for i in range(count):
                p,g=generate(split,family,i)
                assert p["id"]==g["id"] and p["id"] not in ids and g["seed"] not in seeds
                ids.add(p["id"]);seeds.add(g["seed"])
                assert set(g["gold"])<=set(p["docs"]) and 1<=len(g["gold"])<=4
                assert all(p["versions"].get(x)==p["version"] for x in g["gold"])
                assert set(p["required"])<=set(g["gold"])
                assert all(set(v)<=set(p["docs"]) for v in p["deps"].values())
                assert generate(split,family,i)==(p,g)
                assert "gold" not in p and "seed" not in p
                # Exact observable fingerprint excludes ID; no semantic independence claim.
                h=digest({k:v for k,v in p.items() if k!="id"})
                assert h not in seen,(p["id"],seen.get(h))
                seen[h]=p["id"]
                rows.append({"id":p["id"],"split":split,"family":family,"public_sha256":digest(p),"private_sha256":digest(g),"files":len(p["docs"]),"gold_count":len(g["gold"])})
    return {"status":"synthetic_fixture_audit_only","counts":{s:n*len(FAMILIES) for s,(_,n) in SPLITS.items()},
            "total":len(rows),"unique_observable_fingerprints":len(seen),"rows":rows}
def write_development(out):
    # Only development observations/labels exported; calibration/evaluation
    # material is generated later by trusted orchestration, not mounted in runner.
    out.mkdir(parents=True,exist_ok=True)
    for family in FAMILIES:
        for i in range(SPLITS["development"][1]):
            p,g=generate("development",family,i)
            for name,obj in (("public",p),("private",g)):
                folder=out/name;folder.mkdir(exist_ok=True)
                (folder/(p["id"]+".json")).write_bytes(canonical(obj))
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,required=True);args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    result=audit();(args.out/"manifest.json").write_bytes(canonical(result))
    print(json.dumps({k:v for k,v in result.items() if k!="rows"},sort_keys=True))
