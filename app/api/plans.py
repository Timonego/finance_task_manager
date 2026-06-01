from fastapi import APIRouter, Depends, status

from app.api.deps import Pagination, get_finance_service, pagination_params
from app.schemas.common import Page
from app.schemas.plan import PlanCreate, PlanRead, PlanUpdate
from app.services.finance_service import FinanceService

router = APIRouter(prefix="/plans", tags=["plans"])


@router.post("", response_model=PlanRead, status_code=status.HTTP_201_CREATED)
def create_plan(
    payload: PlanCreate,
    service: FinanceService = Depends(get_finance_service),
) -> PlanRead:
    return service.create_plan(payload)


@router.get("", response_model=Page[PlanRead])
def list_plans(
    page: Pagination = Depends(pagination_params),
    service: FinanceService = Depends(get_finance_service),
) -> Page[PlanRead]:
    items, total = service.list_plans(limit=page.limit, offset=page.offset)
    return Page(items=items, total=total, limit=page.limit, offset=page.offset)


@router.get("/{plan_id}", response_model=PlanRead)
def get_plan(
    plan_id: int,
    service: FinanceService = Depends(get_finance_service),
) -> PlanRead:
    return service.get_plan(plan_id)


@router.put("/{plan_id}", response_model=PlanRead)
def update_plan(
    plan_id: int,
    payload: PlanUpdate,
    service: FinanceService = Depends(get_finance_service),
) -> PlanRead:
    return service.update_plan(plan_id, payload)


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plan(
    plan_id: int,
    service: FinanceService = Depends(get_finance_service),
) -> None:
    service.delete_plan(plan_id)
