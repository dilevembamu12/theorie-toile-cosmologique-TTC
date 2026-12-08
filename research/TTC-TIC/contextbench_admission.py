"""A04 admission prototype: trusted metadata and manifest, no gold."""
import hashlib,json
FIELDS=frozenset(("instance_id","original_inst_id","repo","language","base_commit","source"))
DIGEST="89505812402d36c7c074d8a4e880a9ac21dcc7f0a3f42f42524738e969956a8a"
SOURCE="35419d840515fa73d9ea9665f29a3c286924edc12bad2738b800269144629a3a"
def admit(metadata,manifest_bytes,inventory_bytes,partition):
    if partition not in ("development","validation","pilot"):
        raise PermissionError("partition not authorized")
    if hashlib.sha256(manifest_bytes).hexdigest()!=DIGEST or hashlib.sha256(inventory_bytes).hexdigest()!=SOURCE:
        raise ValueError("unverified inputs")
    if set(metadata)!=FIELDS or any(type(v) is not str or not v.strip() for v in metadata.values()):
        raise ValueError("metadata schema violation")
    rows=[r for r in json.loads(manifest_bytes)["rows"] if r["instance_id"]==metadata["instance_id"]]
    originals=[r for r in json.loads(inventory_bytes) if r["instance_id"]==metadata["instance_id"]]
    if len(rows)!=1 or len(originals)!=1 or originals[0]!=metadata or rows[0]["partition"]!=partition or rows[0]["repo"]!=metadata["repo"]:
        raise PermissionError("mission outside authorized partition or metadata mismatch")
    return dict(metadata)
