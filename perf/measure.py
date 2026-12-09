import gc
import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

for _ in range(20):
    parse_orders(SAMPLE)


def one_round():
    times = []
    for _ in range(RUNS):
        start = time.perf_counter()
        parse_orders(SAMPLE)
        times.append((time.perf_counter() - start) * 1000)
    times.sort()
    return times[int(0.95 * RUNS) - 1], times[int(0.99 * RUNS) - 1]


gc.collect()
gc.disable()
rounds = [one_round() for _ in range(3)]
gc.enable()
p95 = min(r[0] for r in rounds)
p99 = min(r[1] for r in rounds)

tracemalloc.start()
parse_orders(SAMPLE)
_, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
peak_kb = peak / 1024

result = {"p95_ms": p95, "p99_ms": p99, "peak_kb": peak_kb}
with open(sys.argv[1], "w") as f:
    json.dump(result, f)
print(f"p95={p95:.3f} ms  p99={p99:.3f} ms  peak={peak_kb:.1f} KB -> {sys.argv[1]}")
