"""Dashboard analytics schemas."""
from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_customers: int
    active_customers: int
    total_visits: int
    visits_today: int
    rewards_redeemed: int


class VisitPoint(BaseModel):
    date: str
    count: int


class HeatmapCell(BaseModel):
    dow: int  # 0 = Sunday
    hour: int  # 0-23
    count: int
