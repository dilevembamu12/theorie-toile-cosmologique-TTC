"""Development-only diagnostic of synthetic fixture construction.
Not a retrieval candidate, not calibration, not an evaluation rerun."""
import argparse,collections,json,statistics
from pathlib import Path
from contextbench_regulator_fixtures import generate,FAMILIES,SPLITS,canonical
from contextbench_baselines import tokens,rank
from contextbench_embedding_calibration import serialize

def marker_paths(docs):
    # Deliberately exploits a generator artifact; diagnostic, never a baseline.
    return {p for p,t in docs.items() if len(t.splitlines())>=2 and t.splitlines()[1] in
            {"validate input","return result","update record","check invariant"}}

def f1(selected,gold):
    s=set(selected);g=set(gold)
    return 2*len(s&g)/(len(s)+len(g)) if s or g else 1.

def inspect():
    rows=[]
    for family in FAMILIES:
        for i in range(SPLITS["development"][1]):
            p,g=generate("development",family,i)
            d=p["docs"];gold=set(g["gold"]);other=set(d)-gold;q=set(tokens(p["query"]))
            overlap={x:len(q&set(tokens(x+" "+t)))/len(q) for x,t in d.items()}
            marker=marker_paths(d)
            # This diagnostic can read gold. It is never passed to a retrieval policy.
            rows.append({"id":p["id"],"family":family,"query":p["query"],"gold_count":len(gold),
                "gold_mean_overlap":statistics.mean(overlap[x] for x in gold),
                "other_mean_overlap":statistics.mean(overlap[x] for x in other),
                "all_other_strictly_above_gold":min(overlap[x] for x in other)>max(overlap[x] for x in gold),
                "marker_f1":f1(marker,gold),"marker_exact":marker==gold,
                "required_label_count":len(p["required"]),
                "gold_exceeds_file_cap":len(gold)>p["max_files"],
                "gold_exceeds_byte_cap":len(serialize(sorted(gold),d).encode())>p["max_bytes"],
                "bm25_top1_gold":rank(p["query"],d,"bm25",1)[0] in gold})
    groups={}
    for family in FAMILIES:
        r=[x for x in rows if x["family"]==family]
        groups[family]={"n":len(r),"queries":len({x["query"] for x in r}),
            **{k:statistics.mean(x[k] for x in r) for k in ("gold_mean_overlap","other_mean_overlap","marker_f1")},
            **{k:sum(x[k] for x in r) for k in ("all_other_strictly_above_gold","marker_exact","required_label_count","gold_exceeds_file_cap","gold_exceeds_byte_cap","bm25_top1_gold")}}
    return {"status":"development_only_fixture_diagnostic","scenarios":len(rows),"groups":groups,"rows":rows,
      "limitations":["marker rule is a known generator artifact, not transferable semantics","no calibration or evaluation generated","no dense rerun or external annotation","full-gold caps are upper-bound diagnostics, not exact feasible oracle"]}
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);v=a.parse_args()
    r=inspect();v.out.parent.mkdir(parents=True,exist_ok=True);v.out.write_bytes(canonical(r));print(json.dumps({k:v for k,v in r.items() if k!="rows"},sort_keys=True))
