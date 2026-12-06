import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

# warm-up so the first timings are not inflated
for _ in range(5):
    parse_orders(SAMPLE)

# Latency: time parse_orders(SAMPLE) 200 times, in milliseconds
times = []
for _ in range(RUNS):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    times.append((time.perf_counter() - start) * 1000)

times.sort()
p95 = times[int(0.95 * RUNS) - 1]
p99 = times[int(0.99 * RUNS) - 1]

# Memory: measured in a separate call, because tracemalloc slows timing down
tracemalloc.start()
parse_orders(SAMPLE)
_, peak_bytes = tracemalloc.get_traced_memory()
tracemalloc.stop()
peak_kb = peak_bytes / 1024

result = {"p95_ms": round(p95, 4), "p99_ms": round(p99, 4), "peak_kb": round(peak_kb, 1)}
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    json.dump(result, fh)
print(f"p95 = {p95:.3f} ms, p99 = {p99:.3f} ms, peak = {peak_kb:.1f} KB -> {sys.argv[1]}")
