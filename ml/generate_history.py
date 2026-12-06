import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600

df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
})
# Task 2 features
# test_duration_trend: % change of test-suite duration vs recent builds
#   (positive = tests getting slower, a warning sign)
# author_recent_commits: commits by the same author in the last 30 days
#   (more recent activity = more familiar with the code)
df["test_duration_trend"] = rng.normal(0, 10, n).round(1)
df["author_recent_commits"] = rng.integers(0, 30, n)

# TODO 1: failure score grows with risky features (+ negative intercept + noise)
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.06 * df["test_duration_trend"]
    - 0.06 * df["author_recent_commits"]
    - 2.33
    + rng.normal(0, 0.5, n)
)

# TODO 2: score -> probability -> sampled 0/1 label
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)

df.to_csv("ml/build_history.csv", index=False)
print(f"build_history.csv: {n} builds, failure rate {df['failed'].mean():.0%}")

# TODO 3: 5 tests x 20 runs; three of them are flaky
fail_chance = {
    "test_parse_orders": 0.0,
    "test_order_total": 0.0,
    "test_bad_line_raises": 0.0,
    "test_checkout_flow": 0.35,
    "test_payment_api": 0.45,
}
rows = []
for test, chance in fail_chance.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < chance else "pass"
        rows.append({"test": test, "run": run, "result": result})

pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)
print("test_runs.csv: 5 tests x 20 runs")
