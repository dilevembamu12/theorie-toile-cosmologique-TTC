"""A06.D mission provenance contract: synthetic fixtures only; real gate closed."""
import hashlib,hmac,json,re
from contextbench_admission import FIELDS
from contextbench_secure_evaluator import canonical,mac,require,strict

REVISION="c2855792b006af41c67202d33883fb9d46362853"
MAX_TASK_BYTES=65536
PRIVATE_FIELDS=frozenset(("gold_context","patch","test_patch","f2p","p2p","repo_url"))
def sha(raw):return hashlib.sha256(raw).hexdigest()
def hexhash(s,n=64):return type(s) is str and re.fullmatch("[0-9a-f]{"+str(n)+"}",s) is not None

def validate_metadata(m):
    require(type(m) is dict and set(m)==FIELDS,"metadata fields")
    require(all(type(v) is str and v.strip()==v and 0<len(v)<=512 for v in m.values()),"metadata values")
    require(hexhash(m["base_commit"],40),"commit")
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",m["repo"]) is not None,"repo")
    require(all(x not in (".","..") for x in m["repo"].split("/")),"repo traversal")
    require(all(ord(c)>=32 and ord(c)!=127 for v in m.values() for c in v),"control character")
    return dict(m)

def validate_task(task):
    require(type(task) is bytes and 0<len(task)<=MAX_TASK_BYTES,"task bytes")
    try:s=task.decode("utf-8","strict")
    except UnicodeError:raise ValueError("task encoding") from None
    require(bool(s.strip()) and all(ord(c)>=32 or c in "\n\r\t" for c in s) and "\x7f" not in s,"task text")
    return s

def build_synthetic(metadata,task,snapshot_sha256,campaign,reviewer,review_id,source_sha256):
    m=validate_metadata(metadata);validate_task(task)
    require(m["instance_id"].startswith("synthetic-") and m["source"]=="synthetic-fixture","real gate closed")
    for v in (campaign,reviewer,review_id):
        require(type(v) is str and re.fullmatch(r"[a-z0-9-]{1,64}",v) is not None,"identifier")
    require(hexhash(snapshot_sha256) and hexhash(source_sha256),"hash")
    return {"schema":"ttc-mission-v1","scope":"synthetic","campaign":campaign,"metadata":m,
            "task_sha256":sha(task),"snapshot_manifest_sha256":snapshot_sha256,
            "source_sha256":source_sha256,"reviewer":reviewer,"review_id":review_id,
            "review_status":"synthetic_only"}

def admit_synthetic(manifest,signature,key,task,expected_campaign,expected_source_sha256,expected_snapshot_sha256):
    require(type(manifest) is dict and set(manifest)=={"schema","scope","campaign","metadata","task_sha256","snapshot_manifest_sha256","source_sha256","reviewer","review_id","review_status"},"manifest schema")
    require(type(signature) is str and hmac.compare_digest(mac(key,{"action":"mission-admit","manifest":manifest}),signature),"signature")
    require(manifest["schema"]=="ttc-mission-v1" and manifest["scope"]=="synthetic" and manifest["review_status"]=="synthetic_only","scope")
    rebuilt=build_synthetic(manifest["metadata"],task,expected_snapshot_sha256,expected_campaign,manifest["reviewer"],manifest["review_id"],expected_source_sha256)
    require(rebuilt==manifest,"binding mismatch")
    return {"mission_id":manifest["metadata"]["instance_id"],"task":validate_task(task),
            "repo":manifest["metadata"]["repo"],"base_commit":manifest["metadata"]["base_commit"],
            "snapshot_manifest_sha256":expected_snapshot_sha256,"contract_sha256":sha(canonical(manifest))}

def admit_real(*args,**kwargs):
    raise PermissionError("A04 real-data gate closed; no real admission implemented")
