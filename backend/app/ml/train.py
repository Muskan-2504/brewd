"""Train the churn model on synthetic café-like data and save it.

Run offline:  python -m app.ml.train

The model is trained on synthetic data (there is no real data on day one) and
the resulting ``model.joblib`` is committed so scoring works without a training
step. The pipeline — not the accuracy — is the deliverable; swapping in real
labelled data later is a one-line change to the data source.
"""
from app.ml.model import MODEL_PATH


def main() -> None:
    import joblib
    import lightgbm as lgb
    import numpy as np

    rng = np.random.default_rng(42)
    n = 6000
    recency = rng.exponential(20.0, n)
    frequency = rng.poisson(8.0, n) + 1
    tenure = frequency * rng.uniform(3.0, 20.0, n) + recency
    avg_gap = tenure / np.maximum(frequency, 1)

    # A customer is more likely to have churned when they haven't visited in a
    # while, visit rarely, and have long gaps between visits.
    logit = -2.0 + 0.09 * recency - 0.18 * frequency + 0.04 * avg_gap
    prob = 1.0 / (1.0 + np.exp(-logit))
    label = (rng.uniform(0.0, 1.0, n) < prob).astype(int)

    features = np.column_stack([recency, frequency, tenure, avg_gap])
    dataset = lgb.Dataset(features, label=label)
    params = {
        "objective": "binary",
        "num_leaves": 31,
        "learning_rate": 0.05,
        "verbosity": -1,
    }
    model = lgb.train(params, dataset, num_boost_round=200)
    joblib.dump(model, MODEL_PATH)
    print(f"saved model to {MODEL_PATH} (synthetic churn rate {label.mean():.2f})")


if __name__ == "__main__":
    main()
