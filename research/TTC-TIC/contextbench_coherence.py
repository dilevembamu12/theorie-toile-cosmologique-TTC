"""A05.04.C: finite explicit coherence diagnostics, synthetic only."""
from itertools import product

def classify(possible,compatible):
    b,s=set(possible),set(compatible)
    if not b:return "Infeasible"
    if b<=s:return "ROBUST"
    if not b&s:return "INCOMPATIBLE"
    return "MIXED"

def solutions(domains,relations,max_states=65536):
    names=sorted(domains);ds=[tuple(domains[n]) for n in names]
    if not names or any(not d for d in ds):raise ValueError("nonempty domains required")
    if any(len(set(d))!=len(d) for d in ds):raise ValueError("duplicate domain value")
    count=1
    for d in ds:count*=len(d)
    if count>max_states:raise ValueError("state bound exceeded")
    for a,b,pairs in relations:
        if a==b or a not in domains or b not in domains:raise ValueError("invalid relation")
        if any(x not in domains[a] or y not in domains[b] for x,y in pairs):raise ValueError("invalid relation value")
    out=[]
    for values in product(*ds):
        x=dict(zip(names,values))
        if all((x[a],x[b]) in pairs for a,b,pairs in relations):out.append(values)
    return out

def profile(docs,selected,dependencies,expected_version,versions):
    s=set(selected)
    if len(s)!=len(selected) or not s<=set(docs):raise ValueError("invalid selection")
    if not set(dependencies)<=set(docs) or any(not set(v)<=set(docs) for v in dependencies.values()):raise ValueError("invalid dependencies")
    if not set(versions)<=set(docs):raise ValueError("invalid version map")
    known_edges={(p,q) for p in s for q in dependencies.get(p,())}
    missing=sorted((p,q) for p,q in known_edges if q not in s)
    unknown_dependencies=sorted(s-set(dependencies))
    unknown_versions=sorted(p for p in s if versions.get(p) is None)
    mismatches=sorted(p for p in s if versions.get(p) is not None and versions[p]!=expected_version)
    version_status="FAIL" if mismatches else "Unknown" if unknown_versions else "PASS" if s else "NA"
    # Dependency coverage is a soft diagnostic, not logical truth or a universal requirement.
    structural_status="Unknown" if unknown_dependencies else "Known" if known_edges else "NA"
    return {"structural":{"status":structural_status,"value":1-len(missing)/len(known_edges) if structural_status=="Known" else None,
                          "known_edges":len(known_edges),"missing_edges":missing,"unknown_sources":unknown_dependencies},
            "version":{"status":version_status,"mismatches":mismatches,"unknown":unknown_versions},
            "epistemic":{"status":"Unknown","value":None},
            "coverage":{"selected":len(s),"dependency_sources_known":len(s)-len(unknown_dependencies)}}
