from fastapi import APIRouter, Depends

from app.api.deps import get_stats_service
from app.schemas.stats import CategoryStats, MonthStats
from app.services.stats_service import StatsService

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/month/{plan_id}", response_model=MonthStats)
def month_stats(
    plan_id: int,
    service: StatsService = Depends(get_stats_service),
) -> MonthStats:
    return service.month_stats(plan_id)


@router.get("/categories/{plan_id}", response_model=CategoryStats)
def category_stats(
    plan_id: int,
    service: StatsService = Depends(get_stats_service),
) -> CategoryStats:
    return service.category_stats(plan_id)
