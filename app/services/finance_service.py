from datetime import date

from sqlalchemy.orm import Session

from app.models.enums import TaskCategory, TaskStatus
from app.models.expense import Expense
from app.models.plan import MonthlyPlan
from app.models.task import Task
from app.repositories.expense_repository import ExpenseRepository
from app.repositories.plan_repository import PlanRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.expense import ExpenseCreate
from app.schemas.plan import PlanCreate, PlanUpdate
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.exceptions import NotFoundError
from app.utils.calculations import compute_task_status


class FinanceService:
    """Orchestrates plans, tasks and expenses with business rules."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.plans = PlanRepository(db)
        self.tasks = TaskRepository(db)
        self.expenses = ExpenseRepository(db)

    # ------------------------------------------------------------------ Plans
    def create_plan(self, data: PlanCreate) -> MonthlyPlan:
        plan = MonthlyPlan(**data.model_dump())
        return self.plans.create(plan)

    def list_plans(self, limit: int, offset: int) -> tuple[list[MonthlyPlan], int]:
        return self.plans.list(limit=limit, offset=offset), self.plans.count()

    def get_plan(self, plan_id: int) -> MonthlyPlan:
        plan = self.plans.get(plan_id)
        if plan is None:
            raise NotFoundError(f"Plan {plan_id} not found")
        return plan

    def update_plan(self, plan_id: int, data: PlanUpdate) -> MonthlyPlan:
        plan = self.get_plan(plan_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(plan, field, value)
        return self.plans.update(plan)

    def delete_plan(self, plan_id: int) -> None:
        plan = self.get_plan(plan_id)
        self.plans.delete(plan)

    # ------------------------------------------------------------------ Tasks
    def create_task(self, plan_id: int, data: TaskCreate) -> Task:
        self.get_plan(plan_id)  # ensures the plan exists (404 otherwise)
        task = Task(
            plan_id=plan_id,
            title=data.title,
            category=data.category,
            planned_amount=data.planned_amount,
            actual_amount=0.0,
            status=TaskStatus.PLANNED,
        )
        return self.tasks.create(task)

    def list_tasks(
        self,
        plan_id: int,
        *,
        category: TaskCategory | None,
        status: TaskStatus | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Task], int]:
        self.get_plan(plan_id)
        items = self.tasks.list_by_plan(
            plan_id,
            category=category,
            status=status,
            limit=limit,
            offset=offset,
        )
        total = self.tasks.count_by_plan(plan_id, category=category, status=status)
        return items, total

    def get_task(self, task_id: int) -> Task:
        task = self.tasks.get(task_id)
        if task is None:
            raise NotFoundError(f"Task {task_id} not found")
        return task

    def update_task(self, task_id: int, data: TaskUpdate) -> Task:
        task = self.get_task(task_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(task, field, value)
        # Re-evaluate status because planned_amount may have changed.
        task.status = compute_task_status(task.actual_amount, task.planned_amount)
        return self.tasks.update(task)

    def delete_task(self, task_id: int) -> None:
        task = self.get_task(task_id)
        self.tasks.delete(task)

    # --------------------------------------------------------------- Expenses
    def add_expense(self, task_id: int, data: ExpenseCreate) -> Expense:
        task = self.get_task(task_id)
        expense = Expense(
            task_id=task_id,
            amount=data.amount,
            description=data.description,
            expense_date=data.expense_date or date.today(),
        )
        created = self.expenses.create(expense)

        # Recalculate the task's actual spend and status.
        task.actual_amount = round(task.actual_amount + data.amount, 2)
        task.status = compute_task_status(task.actual_amount, task.planned_amount)
        self.tasks.update(task)
        return created

    def list_expenses(
        self, task_id: int, *, limit: int, offset: int
    ) -> tuple[list[Expense], int]:
        self.get_task(task_id)
        items = self.expenses.list_by_task(task_id, limit=limit, offset=offset)
        total = self.expenses.count_by_task(task_id)
        return items, total
