from sqlalchemy.orm import Session

from app.repositories.plan_repository import PlanRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.stats import CategoryStat, CategoryStats, MonthStats
from app.services.exceptions import NotFoundError
from app.utils.calculations import (
    completion_percentage,
    overspent_amount,
    remaining_budget,
)


class StatsService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.plans = PlanRepository(db)
        self.tasks = TaskRepository(db)

    def _get_plan_or_404(self, plan_id: int):
        plan = self.plans.get(plan_id)
        if plan is None:
            raise NotFoundError(f"Plan {plan_id} not found")
        return plan

    def month_stats(self, plan_id: int) -> MonthStats:
        plan = self._get_plan_or_404(plan_id)
        tasks = self.tasks.list_by_plan(plan_id, limit=10_000, offset=0)

        total_planned = round(sum(t.planned_amount for t in tasks), 2)
        total_actual = round(sum(t.actual_amount for t in tasks), 2)

        return MonthStats(
            plan_id=plan_id,
            total_planned=total_planned,
            total_actual=total_actual,
            remaining_budget=remaining_budget(plan.planned_budget, total_actual),
            overspent_amount=overspent_amount(plan.planned_budget, total_actual),
            completion_percentage=completion_percentage(
                total_actual, plan.planned_budget
            ),
        )

    def category_stats(self, plan_id: int) -> CategoryStats:
        self._get_plan_or_404(plan_id)
        tasks = self.tasks.list_by_plan(plan_id, limit=10_000, offset=0)

        buckets: dict[str, CategoryStat] = {}
        for task in tasks:
            key = task.category.value
            bucket = buckets.get(key)
            if bucket is None:
                buckets[key] = CategoryStat(
                    planned=round(task.planned_amount, 2),
                    actual=round(task.actual_amount, 2),
                )
            else:
                bucket.planned = round(bucket.planned + task.planned_amount, 2)
                bucket.actual = round(bucket.actual + task.actual_amount, 2)

        return CategoryStats(plan_id=plan_id, categories=buckets)
