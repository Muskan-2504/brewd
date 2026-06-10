# Churn prediction (in-process ML)

One model, served inside the FastAPI app — no separate ML service.

| File | Responsibility |
|---|---|
| `features.py` | Feature engineering: recency, frequency, tenure, avg inter-visit gap, gap trend. |
| `train.py`    | Offline training on (synthetic, then real) data → `model.joblib`. |
| `score.py`    | Load `model.joblib` at startup; score customers (nightly batch + on each visit). |

**Label:** a customer is "churned" if they have no visit within 30 days.
**Model:** LightGBM binary classifier → `churn_score` (0–1) + band (low / medium / high)
written back to the `customers` table.
