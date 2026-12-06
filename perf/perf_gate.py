import json
import sys

LIMIT = 0.10  # fail if more than 10% slower


def load_p95(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)["p95_ms"]


# TODO 1: read both p95 values
baseline = load_p95("perf/baseline.json")
current = load_p95("perf/current.json")

# TODO 2: fail if current is more than 10% worse
if current > baseline * (1 + LIMIT):
    change = (current / baseline - 1) * 100
    print(f"Performance regression: p95 {current:.3f} ms vs baseline "
          f"{baseline:.3f} ms (+{change:.1f}%, limit {LIMIT:.0%})")
    sys.exit(1)

# TODO 3
print(f"Performance OK (p95 {current:.3f} ms vs baseline {baseline:.3f} ms)")
