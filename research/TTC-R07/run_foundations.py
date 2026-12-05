"""Isolated regression runner for TTC-R01 through TTC-R23 (Python 3.13)."""
import argparse
import importlib.metadata
import json
import pathlib
import re
import subprocess
import sys

BASE = pathlib.Path(__file__).resolve().parent.parent
EXPECTED = {"01": 8, "02": 11, "03": 16, "04": 14, "05": 16, "06": 15, "08": 14, "09": 12, "10": 14, "11": 12, "12": 14, "13": 14, "14": 15, "15": 18, "16": 13, "17": 16, "18": 16, "19": 16, "20": 18, "21": 45, "22": 81, "23": 42}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=pathlib.Path, default=None)
    args = parser.parse_args()
    report = {"python": sys.version.split()[0], "dependencies": {
        k: importlib.metadata.version(k) for k in ("numpy", "sympy", "scipy")}, "suites": []}
    # Reject a test-bearing research stage omitted from the regression registry.
    discovered = {p.name.removeprefix("TTC-R") for p in BASE.glob("TTC-R[0-9][0-9]") if p.is_dir() and any(p.glob("test_*.py"))}
    unregistered = sorted(discovered - set(EXPECTED))
    if unregistered:
        print("ERROR: unregistered research test suites: " + ", ".join(unregistered), file=sys.stderr)
        return 1
    for stage, minimum in EXPECTED.items():
        folder = BASE / ("TTC-R" + stage)
        print(f"\n=== TTC-R{stage} (minimum {minimum}) ===", flush=True)
        p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py", "-v"],
                           cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120)
        print(p.stdout, end="", flush=True)
        counts = re.findall(r"^Ran (\d+) tests? in ([\d.]+)s$", p.stdout, re.MULTILINE)
        count, seconds = (int(counts[-1][0]), float(counts[-1][1])) if counts else (0, None)
        # Require ordinary success, not a success with skips or expected failures.
        ok = p.returncode == 0 and count >= minimum and bool(re.search(r"^OK$", p.stdout, re.MULTILINE))
        report["suites"].append({"stage": "TTC-R"+stage, "minimum": minimum, "tests": count, "seconds": seconds, "passed": ok, "returncode": p.returncode})
    report["total"] = sum(r["tests"] for r in report["suites"])
    report["passed"] = all(r["passed"] for r in report["suites"])
    payload = json.dumps(report, indent=2)
    print(payload)
    if args.report:
        args.report.write_text(payload+"\n", encoding="utf-8")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
