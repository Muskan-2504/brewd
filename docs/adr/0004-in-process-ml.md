# ADR 0004 — In-process LightGBM churn scoring, not a separate ML service

**Status:** Accepted

**Context.** The original design put churn/CLV in a dedicated Python ML service.
A single café's customer base scores in milliseconds.

**Decision.** Train a LightGBM churn model offline on synthetic data, commit the
`model.joblib` artifact, and score **in-process** inside the API. `numpy`,
`joblib`, and the model are imported lazily so the app still starts without the
ML extras. A nightly APScheduler job re-scores every tenant; owners can also
re-score on demand.

**Consequences.**
- No network hop, no second deployable, no cross-service coordination.
- Honest about data: trained on synthetic café-like data (there is none on day
  one); swapping in real labelled data is a one-line change to the data source.
- Trade-off: scoring shares the API process — extract it only when load demands.
