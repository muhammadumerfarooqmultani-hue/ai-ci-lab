import json
import os
import sys

# metric -> (environment variable, default allowed increase)
CHECKS = {
    "p95_ms": ("PERF_P95_LIMIT", 0.10),
    "p99_ms": ("PERF_P99_LIMIT", 0.20),
    "peak_kb": ("PERF_MEM_LIMIT", 0.15),
}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def limit_for(env_name, default):
    try:
        return float(os.environ.get(env_name, default))
    except ValueError:
        print(f"Ignoring invalid {env_name}={os.environ[env_name]!r}, using {default}")
        return default


baseline = load("perf/baseline.json")
current = load("perf/current.json")

failed = []
print(f"{'metric':<8} {'baseline':>10} {'current':>10} {'change':>8} {'limit':>6}  result")
for metric, (env_name, default) in CHECKS.items():
    limit = limit_for(env_name, default)
    base, cur = baseline[metric], current[metric]
    change = cur / base - 1
    ok = change <= limit
    if not ok:
        failed.append(metric)
    print(f"{metric:<8} {base:>10.3f} {cur:>10.3f} {change:>+8.1%} {limit:>6.0%}  "
          f"{'OK' if ok else 'FAIL'}")

if failed:
    print(f"Performance gate FAILED: {', '.join(failed)} worse than allowed")
    sys.exit(1)

print("Performance OK")
