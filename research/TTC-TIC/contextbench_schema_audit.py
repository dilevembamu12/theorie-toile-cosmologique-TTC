"""A05.01 schema-only inspection in a trusted importer.
Never read rows, statistics, arbitrary metadata values, or annotation content.
"""
import argparse,hashlib,json,tempfile
from pathlib import Path
from contextbench_inventory import DATASET,REVISION,FIELDS,EXPECTED,PARQUET

def describe(schema):
    result=[]
    for field in schema:
        name=field.name
        if not name or len(name)>200 or not all(c.isalnum() or c in "_-" for c in name):
            raise ValueError("unexpected field name")
        result.append({"name":name,"type":str(field.type),"nullable":field.nullable,
                       "classification":"approved_inventory_metadata" if name in FIELDS else "restricted_pending_review"})
    if len({f["name"] for f in result})!=len(result):raise ValueError("duplicate field names")
    if not set(FIELDS).issubset({f["name"] for f in result}):raise ValueError("missing metadata fields")
    return result

def inspect(out):
    import pyarrow.parquet as pq
    from huggingface_hub import HfApi,hf_hub_download
    if HfApi().dataset_info(DATASET,revision=REVISION).sha!=REVISION:
        raise ValueError("revision mismatch")
    report={"dataset":DATASET,"revision":REVISION,"status":"schema_only_no_real_admission","splits":{}}
    with tempfile.TemporaryDirectory() as cache:
        for split,path in PARQUET.items():
            local=Path(hf_hub_download(DATASET,path,repo_type="dataset",revision=REVISION,cache_dir=cache))
            parquet=pq.ParquetFile(local)
            count=parquet.metadata.num_rows
            if count!=EXPECTED[split]:raise ValueError("unexpected row count")
            sha=hashlib.file_digest(local.open("rb"),"sha256").hexdigest()
            fields=describe(parquet.schema_arrow)
            report["splits"][split]={"path":path,"rows":count,"sha256":sha,"fields":fields}
        a,b=report["splits"]["default"]["fields"],report["splits"]["contextbench_verified"]["fields"]
        report["same_schema"]=a==b
        report["limitations"]=["no row values or gold extracted","full parquet downloaded only in temporary trusted cache","field names and types do not establish safe task-text provenance","all non-inventory fields remain restricted"]
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);a=p.parse_args();inspect(a.out)
if __name__=="__main__":main()
