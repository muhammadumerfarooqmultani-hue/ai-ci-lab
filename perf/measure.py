import json
import sys
import time

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
RUNS = 200

# warm-up so the first timings are not inflated
for _ in range(5):
    parse_orders(SAMPLE)

# TODO 1: time parse_orders(SAMPLE) 200 times, in milliseconds
times = []
for _ in range(RUNS):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    times.append((time.perf_counter() - start) * 1000)

# TODO 2: sort and pick the 95th percentile
times.sort()
p95 = times[int(0.95 * RUNS) - 1]

# TODO 3: write {"p95_ms": value} to the file named in argv[1]
with open(sys.argv[1], "w", encoding="utf-8") as fh:
    json.dump({"p95_ms": round(p95, 4)}, fh)
print(f"p95 = {p95:.3f} ms -> {sys.argv[1]}")
