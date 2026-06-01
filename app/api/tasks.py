from fastapi import APIRouter, Depends, Query, status

from app.api.deps import Pagination, get_finance_service, pagination_params
from app.models.enums import TaskCategory, TaskStatus
from app.schemas.common import Page
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.finance_service import FinanceService

# Two routers: one nested under /plans, one flat under /tasks.
plan_tasks_router = APIRouter(prefix="/plans", tags=["tasks"])
tasks_router = APIRouter(prefix="/tasks", tags=["tasks"])


@plan_tasks_router.post(
    "/{plan_id}/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    plan_id: int,
    payload: TaskCreate,
    service: FinanceService = Depends(get_finance_service),
) -> TaskRead:
    return service.create_task(plan_id, payload)


@plan_tasks_router.get("/{plan_id}/tasks", response_model=Page[TaskRead])
def list_plan_tasks(
    plan_id: int,
    category: TaskCategory | None = Query(default=None),
    status_filter: TaskStatus | None = Query(default=None, alias="status"),
    page: Pagination = Depends(pagination_params),
    service: FinanceService = Depends(get_finance_service),
) -> Page[TaskRead]:
    items, total = service.list_tasks(
        plan_id,
        category=category,
        status=status_filter,
        limit=page.limit,
        offset=page.offset,
    )
    return Page(items=items, total=total, limit=page.limit, offset=page.offset)


@tasks_router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    service: FinanceService = Depends(get_finance_service),
) -> TaskRead:
    return service.update_task(task_id, payload)


@tasks_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    service: FinanceService = Depends(get_finance_service),
) -> None:
    service.delete_task(task_id)
