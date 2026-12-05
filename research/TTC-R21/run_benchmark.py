"""Reproduce five original R21 benchmarks without overwriting evidence."""
import json
import subprocess
import sys
from pathlib import Path
from ttc_interactions import scan
from ttc_tf import run as tf
from ttc_interacting_growth import run as growth
from ttc_viability import run as viability

if __name__ == "__main__":
    here=Path(__file__).resolve().parent
    results={"benchmark-results.json":scan(),
             "gpp-benchmark.json":json.loads(subprocess.check_output([sys.executable,"run_gpp.py"],cwd=here,text=True)),
             "tf-benchmark.json":tf(),
             "interacting-growth-benchmark.json":growth(),
             "viability-benchmark.json":viability()}
    print(json.dumps(results,indent=2,allow_nan=False))
