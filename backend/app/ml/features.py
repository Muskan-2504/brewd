"""Feature engineering for churn prediction.

Deliberately simple RFM-style features derived from the denormalised customer
fields — no heavy per-customer visit queries required.
"""
from datetime import datetime

FEATURES = ["recency_days", "frequency", "tenure_days", "avg_gap_days"]


def build_features(
    now: datetime,
    first_seen_at: datetime | None,
    last_seen_at: datetime | None,
    total_visits: int,
) -> list[float]:
    recency = (now - last_seen_at).total_seconds() / 86400 if last_seen_at else 999.0
    tenure = (now - first_seen_at).total_seconds() / 86400 if first_seen_at else 0.0
    frequency = float(total_visits or 0)
    avg_gap = tenure / frequency if frequency > 0 else tenure
    return [recency, frequency, tenure, avg_gap]
