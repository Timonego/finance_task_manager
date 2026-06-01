from dataclasses import dataclass

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.finance_service import FinanceService
from app.services.stats_service import StatsService


def get_finance_service(db: Session = Depends(get_db)) -> FinanceService:
    return FinanceService(db)


def get_stats_service(db: Session = Depends(get_db)) -> StatsService:
    return StatsService(db)


@dataclass
class Pagination:
    limit: int
    offset: int


def pagination_params(
    limit: int = Query(default=50, ge=1, le=200, description="Max items to return"),
    offset: int = Query(default=0, ge=0, description="Items to skip"),
) -> Pagination:
    return Pagination(limit=limit, offset=offset)
