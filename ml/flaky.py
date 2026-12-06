import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])

# TODO 1: 1 for a failed run, 0 for a pass
df["fail"] = (df["result"] == "fail").astype(int)


# TODO 2: a flip is a run whose result differs from the previous run
def count_flips(series):
    return int((series.diff().fillna(0) != 0).sum())


stats = df.groupby("test")["fail"].agg(flips=count_flips, runs="count")

# TODO 3: flip rate = flips / (runs - 1), ranked
stats["flip_rate"] = stats["flips"] / (stats["runs"] - 1)
stats = stats.sort_values("flip_rate", ascending=False)
print(stats.to_string(float_format=lambda v: f"{v:.2f}"))

# TODO 4: quarantine tests with flip rate >= 0.20
flaky = stats[stats["flip_rate"] >= 0.20].index.tolist()
with open("quarantine.txt", "w", encoding="utf-8") as fh:
    fh.writelines(f"{t}\n" for t in flaky)
print(f"Quarantined {len(flaky)} test(s): {', '.join(flaky) or 'none'}")
