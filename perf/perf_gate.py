import json
import os
import sys

P95_THRESHOLD = float(os.environ.get("P95_THRESHOLD", "0.10"))
P99_THRESHOLD = float(os.environ.get("P99_THRESHOLD", "0.20"))
MEM_THRESHOLD = float(os.environ.get("MEM_THRESHOLD", "0.15"))

with open("perf/baseline.json") as f:
    base = json.load(f)
with open("perf/current.json") as f:
    cur = json.load(f)

checks = [
    ("p95_ms", P95_THRESHOLD),
    ("p99_ms", P99_THRESHOLD),
    ("peak_kb", MEM_THRESHOLD),
]
failed = False
for key, limit in checks:
    b, c = base[key], cur[key]
    change = (c - b) / b
    status = "FAIL" if change > limit else "ok"
    if status == "FAIL":
        failed = True
    print(f"{key:8s} baseline={b:10.3f} current={c:10.3f} change={change:+.1%} "
          f"limit=+{limit:.0%} {status}")

if failed:
    print("Performance gate FAILED")
    sys.exit(1)
print("Performance OK")
