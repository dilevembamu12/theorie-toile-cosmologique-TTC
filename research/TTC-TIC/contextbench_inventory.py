"""Metadata-only ContextBench inventory. No gold or patch fields read from parquet."""
import argparse
import hashlib
import json
import re
from pathlib import Path

DATASET = "Contextbench/ContextBench"
REVISION = "c2855792b006af41c67202d33883fb9d46362853"
FIELDS = ("instance_id", "original_inst_id", "repo", "language", "base_commit", "source")
EXPECTED = {"default": 1136, "contextbench_verified": 500}
PARQUET = {"default": "data/full.parquet", "contextbench_verified": "data/contextbench_verified.parquet"}

def validate(rows, expected):
    if len(rows) != expected:
        raise ValueError(f"Unexpected row count: expected {expected}, got {len(rows)}")
    seen = set()
    for row in rows:
        if set(row) != set(FIELDS):
            raise ValueError("Unexpected fields")
        if any(not isinstance(row[k], str) or not row[k].strip() for k in FIELDS):
            raise ValueError("Missing metadata")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", row["repo"]):
            raise ValueError("Invalid repository")
        if not re.fullmatch(r"[0-9a-f]{40}", row["base_commit"]):
            raise ValueError("Invalid commit")
        if row["instance_id"] in seen:
            raise ValueError("Duplicate instance")
        seen.add(row["instance_id"])
    return sorted(rows, key=lambda r: r["instance_id"])

def reconcile(main, verified):
    a = {r["instance_id"]: r for r in main}
    b = {r["instance_id"]: r for r in verified}
    shared = sorted(a.keys() & b.keys())
    conflicts = [i for i in shared if a[i] != b[i]]
    def keys(rows):
        return {(r["repo"].lower(), r["source"], r["original_inst_id"]) for r in rows}
    return {"main": len(a), "verified": len(b), "shared_ids": len(shared),
            "verified_only": len(b.keys()-a.keys()), "shared_metadata_conflicts": conflicts,
            "shared_original_keys": len(keys(main)&keys(verified)),
            "main_repos": len({r["repo"].lower() for r in main}),
            "main_commits": len({(r["repo"].lower(),r["base_commit"]) for r in main}),
            "languages": sorted({r["language"] for r in main}),
            "main_duplicate_original_keys": len(main)-len(keys(main))}

def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)+"\n", encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    from huggingface_hub import HfApi, hf_hub_download
    import pyarrow.parquet as pq
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    api = HfApi()
    info = api.dataset_info(DATASET, revision=REVISION)
    if info.sha != REVISION:
        raise ValueError("Revision mismatch")
    files = api.list_repo_files(DATASET, repo_type="dataset", revision=REVISION)
    rows, hashes, inputs = {}, {}, {}
    for config, expected in EXPECTED.items():
        candidates = [PARQUET[config]]
        if candidates[0] not in files:
            raise ValueError("Missing pinned file: "+candidates[0])
        records = []
        for filename in sorted(candidates):
            local = Path(hf_hub_download(DATASET, filename, repo_type="dataset", revision=REVISION))
            inputs[filename] = hashlib.sha256(local.read_bytes()).hexdigest()
            records.extend(pq.read_table(local, columns=list(FIELDS)).to_pylist())
        print(f"{config}: {len(records)} rows from {candidates}", flush=True)
        rows[config] = validate(records, expected)
        hashes[config+".json"] = write_json(args.out/(config+".json"), rows[config])
    summary = reconcile(rows["default"], rows["contextbench_verified"])
    hashes["summary.json"] = write_json(args.out/"summary.json", summary)
    write_json(args.out/"manifest.json", {"dataset":DATASET,"revision":REVISION,"inputs":inputs,"outputs":hashes,
        "status":"inventory_only_not_confirmatory_split"})
    if summary["shared_metadata_conflicts"]:
        raise ValueError("Shared metadata conflict; inspect inventory")

if __name__ == "__main__":
    main()
