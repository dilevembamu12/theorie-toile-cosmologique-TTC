"""R09.A05.04.A: observable information-deficit tension, synthetic only.
Not a truth measure, not physical tension, not an original optimizer.
"""
import collections,math
from contextbench_baselines import tokens

def profile(query,docs,selected,required_paths=()):
    if len(set(selected))!=len(selected) or not set(selected)<=set(docs):raise ValueError("invalid selection")
    if not set(required_paths)<=set(docs):raise ValueError("invalid public requirements")
    required=set(tokens(query))
    observed=set(t for p in selected for t in tokens(p+" "+docs[p]))
    covered=required&observed
    missing=required-covered
    hard="PASS" if set(required_paths)<=set(selected) else "FAIL"
    return {"information":{"status":"Known" if required else "NA","value":len(missing)/len(required) if required else None,"unit":"fraction","reference":"public_query_terms_v1","missing":sorted(missing)},
            "epistemic":{"status":"Unknown","value":None},
            "contract":{"status":hard,"value":int(hard=="FAIL")}}

def select(query,docs,max_files,required_paths=()):
    if type(max_files) is not int or max_files<0:raise ValueError("invalid budget")
    if not set(required_paths)<=set(docs):raise ValueError("invalid public requirements")
    selected=sorted(set(required_paths))
    if len(selected)>max_files:return {"status":"Infeasible","paths":[],"trace":[]}
    remaining=set(tokens(query));terms={p:set(tokens(p+" "+docs[p])) for p in docs}
    for p in selected:remaining-=terms[p]
    trace=[profile(query,docs,selected,required_paths)]
    while len(selected)<max_files:
        candidates=sorted(set(docs)-set(selected),key=lambda p:(-len(remaining&terms[p]),p))
        if not candidates or not remaining&terms[candidates[0]]:break
        p=candidates[0];selected.append(p);remaining-=terms[p]
        trace.append(profile(query,docs,selected,required_paths))
    return {"status":"Known","paths":selected,"trace":trace}
