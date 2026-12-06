import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

OLD_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
FEATURES = OLD_FEATURES + ["test_duration_trend", "author_recent_commits"]

df = pd.read_csv("ml/build_history.csv")
y = df["failed"]

# One split (same rows) for both feature sets, so the comparison is fair
train_idx, test_idx = train_test_split(
    df.index, test_size=0.25, stratify=y, random_state=42
)


def make_models():
    return {
        "logreg": LogisticRegression(max_iter=5000),
        "forest": RandomForestClassifier(random_state=42),
    }


def evaluate(features):
    X_train, X_test = df.loc[train_idx, features], df.loc[test_idx, features]
    y_train, y_test = y[train_idx], y[test_idx]
    results = {}
    for name, model in make_models().items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        results[name] = {
            "model": model,
            "precision": precision_score(y_test, pred, zero_division=0),
            "recall": recall_score(y_test, pred, zero_division=0),
            "false_alarm": fp / (fp + tn),
            "f1": f1_score(y_test, pred, zero_division=0),
        }
    return results


before = evaluate(OLD_FEATURES)
after = evaluate(FEATURES)

print(f"{'model':<8} {'features':<8} {'precision':>9} {'recall':>7} {'false_alarm':>11} {'f1':>5}")
for label, results in (("before", before), ("after", after)):
    for name, r in results.items():
        print(f"{name:<8} {label:<8} {r['precision']:>9.2f} {r['recall']:>7.2f} "
              f"{r['false_alarm']:>11.2f} {r['f1']:>5.2f}")

# Pick the better model on the new features (higher F1 balances precision and recall)
best = max(after, key=lambda name: after[name]["f1"])
joblib.dump(after[best]["model"], "ml/model.joblib")
print(f"Saved {best} (5 features) to ml/model.joblib")

names = {"logreg": "Logistic regression", "forest": "Random forest"}
rows = [
    "# Build Failure Model: Before vs After New Features",
    "",
    "New features: `test_duration_trend`, `author_recent_commits`.",
    "Same 75/25 stratified split (random_state=42) for every row.",
    "",
    "| Model | Features | Precision | Recall | False alarm rate | F1 |",
    "|---|---|---|---|---|---|",
]
for label, count, results in (("Before", 3, before), ("After", 5, after)):
    for name, r in results.items():
        rows.append(f"| {names[name]} | {label} ({count}) | {r['precision']:.2f} | "
                    f"{r['recall']:.2f} | {r['false_alarm']:.2f} | {r['f1']:.2f} |")
rows += [
    "",
    "## Choice",
    "",
    f"I switched the saved model to **{names[best].lower()}** on all five features because "
    f"it has the best F1 score ({after[best]['f1']:.2f}), with precision "
    f"{after[best]['precision']:.2f}, recall {after[best]['recall']:.2f} and a false alarm "
    f"rate of {after[best]['false_alarm']:.2f}.",
    "",
]
with open("ml/metrics.md", "w", encoding="utf-8") as fh:
    fh.write("\n".join(rows))
print("Wrote ml/metrics.md")
