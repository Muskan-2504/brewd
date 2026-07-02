"""Owner dashboard analytics endpoints. Authentication is enforced by get_db
(which requires a valid principal) and isolation by RLS.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db
from app.ml.score import score_tenant
from app.repositories import analytics as analytics_repo
from app.schemas.analytics import DashboardSummary, HeatmapCell, VisitPoint
from app.schemas.churn import ChurnCustomer, RescoreResponse

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def summary(db: Session = Depends(get_db)) -> DashboardSummary:
    return DashboardSummary(**analytics_repo.summary(db))


@router.get("/visits", response_model=list[VisitPoint])
def visits(
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
) -> list[VisitPoint]:
    return [VisitPoint(**row) for row in analytics_repo.visits_by_day(db, days)]


@router.get("/heatmap", response_model=list[HeatmapCell])
def heatmap(db: Session = Depends(get_db)) -> list[HeatmapCell]:
    return [HeatmapCell(**row) for row in analytics_repo.heatmap(db)]


@router.post("/rescore", response_model=RescoreResponse)
def rescore(db: Session = Depends(get_db)) -> RescoreResponse:
    """Run churn scoring on demand for the caller's tenant."""
    return RescoreResponse(scored=score_tenant(db))


@router.get("/churn", response_model=list[ChurnCustomer])
def churn(
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[ChurnCustomer]:
    return [ChurnCustomer(**row) for row in analytics_repo.churn_list(db, limit)]
