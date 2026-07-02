"""Churn scoring schemas."""
from pydantic import BaseModel


class RescoreResponse(BaseModel):
    scored: int


class ChurnCustomer(BaseModel):
    anon_token: str
    total_visits: int
    last_seen: str
    churn_score: float | None
    churn_band: str | None
