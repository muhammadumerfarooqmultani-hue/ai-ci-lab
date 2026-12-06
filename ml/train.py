import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split

FEATURES = ["files_changed", "lines_changed", "deps_updated"]

df = pd.read_csv("ml/build_history.csv")
X = df[FEATURES]
y = df["failed"]

# TODO 1: 75/25 stratified split with a fixed random_state
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

# TODO 2: the two models
models = {
    "logreg": LogisticRegression(max_iter=5000),
    "forest": RandomForestClassifier(random_state=42),
}

# TODO 3: fit, predict, print precision, recall and false alarm rate
print(f"{'model':<8} {'precision':>9} {'recall':>7} {'false_alarm':>11}")
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    precision = precision_score(y_test, pred, zero_division=0)
    recall = recall_score(y_test, pred, zero_division=0)
    false_alarm = fp / (fp + tn)
    print(f"{name:<8} {precision:>9.2f} {recall:>7.2f} {false_alarm:>11.2f}")

# TODO 4: save the logistic regression model
joblib.dump(models["logreg"], "ml/model.joblib")
print("Saved logistic regression to ml/model.joblib")
