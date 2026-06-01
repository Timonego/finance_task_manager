from fastapi import APIRouter, Depends, status

from app.api.deps import Pagination, get_finance_service, pagination_params
from app.schemas.common import Page
from app.schemas.expense import ExpenseCreate, ExpenseRead
from app.services.finance_service import FinanceService

router = APIRouter(prefix="/tasks", tags=["expenses"])


@router.post(
    "/{task_id}/expenses",
    response_model=ExpenseRead,
    status_code=status.HTTP_201_CREATED,
)
def add_expense(
    task_id: int,
    payload: ExpenseCreate,
    service: FinanceService = Depends(get_finance_service),
) -> ExpenseRead:
    return service.add_expense(task_id, payload)


@router.get("/{task_id}/expenses", response_model=Page[ExpenseRead])
def list_expenses(
    task_id: int,
    page: Pagination = Depends(pagination_params),
    service: FinanceService = Depends(get_finance_service),
) -> Page[ExpenseRead]:
    items, total = service.list_expenses(
        task_id, limit=page.limit, offset=page.offset
    )
    return Page(items=items, total=total, limit=page.limit, offset=page.offset)
