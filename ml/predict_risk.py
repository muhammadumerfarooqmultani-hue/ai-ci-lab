import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = [
    "files_changed", "lines_changed", "deps_updated",
    "test_duration_trend", "author_recent_commits",
]


def git(*args):
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


def diff_features(base):
    """Run git diff against base and return the 3 features as a dict."""
    files = lines = deps = 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, deleted, path = row.split("\t", 2)
        # binary files show "-" instead of a number
        added = 0 if added == "-" else int(added)
        deleted = 0 if deleted == "-" else int(deleted)
        files += 1
        lines += added + deleted
        if path.endswith("requirements.txt"):
            deps += added
    return {"files_changed": files, "lines_changed": lines, "deps_updated": deps}


def author_recent_commits():
    """Commits in the last 30 days by the author of the newest commit."""
    author = git("log", "-1", "--format=%ae").strip()
    log = git("log", "--since=30.days", f"--author={author}", "--format=%H")
    return len(log.splitlines())


def test_duration_trend():
    """% change in test-suite duration, supplied by CI (0 when unknown)."""
    try:
        return float(os.environ.get("TEST_DURATION_TREND", "0"))
    except ValueError:
        return 0.0


feats = diff_features(sys.argv[1] if len(sys.argv) > 1 else "origin/main")
feats["test_duration_trend"] = test_duration_trend()
feats["author_recent_commits"] = author_recent_commits()

# TODO 1: load the model and get the failure probability
model = joblib.load("ml/model.joblib")
X = pd.DataFrame([feats], columns=FEATURES)
probability = float(model.predict_proba(X)[0][1])

# TODO 2: map probability to LOW / MEDIUM / HIGH
if probability < 0.30:
    level = "LOW"
elif probability < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

# TODO 3: print the level and the top 2 reasons
if hasattr(model, "coef_"):
    weights = model.coef_[0]
else:  # tree models have no coefficients
    weights = model.feature_importances_
scores = {f: w * feats[f] for f, w in zip(FEATURES, weights)}
reasons = sorted(scores, key=scores.get, reverse=True)[:2]

print(f"Build risk: {level} ({probability:.2f})")
for r in reasons:
    print(f"  - {r} = {feats[r]}")

# TODO 4: write risk_comment.md and risk_level.txt
action = {
    "LOW": "Fast path: core tests only",
    "MEDIUM": "Full test suite",
    "HIGH": "Full test suite and extra review",
}[level]
lines = [
    "## AI Build Risk Report",
    "",
    f"**Risk level:** {level} ({probability:.2f})",
    f"**Pipeline action:** {action}",
    "",
    "| Feature | Value |",
    "|---|---|",
]
lines += [f"| {f} | {feats[f]} |" for f in FEATURES]
lines += ["", "**Top reasons:** " + ", ".join(reasons), ""]
with open("risk_comment.md", "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
with open("risk_level.txt", "w", encoding="utf-8") as fh:
    fh.write(level + "\n")

# TODO 5: expose the level to GitHub Actions
github_output = os.environ.get("GITHUB_OUTPUT")
if github_output:
    with open(github_output, "a", encoding="utf-8") as fh:
        fh.write(f"level={level}\n")
