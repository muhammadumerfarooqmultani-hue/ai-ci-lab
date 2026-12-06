# Build Failure Model: Before vs After New Features

New features: `test_duration_trend`, `author_recent_commits`.
Same 75/25 stratified split (random_state=42) for every row.

| Model | Features | Precision | Recall | False alarm rate | F1 |
|---|---|---|---|---|---|
| Logistic regression | Before (3) | 0.63 | 0.56 | 0.24 | 0.60 |
| Random forest | Before (3) | 0.57 | 0.48 | 0.27 | 0.53 |
| Logistic regression | After (5) | 0.77 | 0.62 | 0.14 | 0.69 |
| Random forest | After (5) | 0.67 | 0.59 | 0.22 | 0.63 |

## Choice

I switched the saved model to **logistic regression** on all five features because it has the best F1 score (0.69), with precision 0.77, recall 0.62 and a false alarm rate of 0.14.
