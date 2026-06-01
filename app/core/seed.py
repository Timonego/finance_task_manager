import logging
from datetime import date

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.enums import TaskCategory
from app.schemas.expense import ExpenseCreate
from app.schemas.plan import PlanCreate
from app.schemas.task import TaskCreate
from app.services.finance_service import FinanceService

logger = logging.getLogger("finance.seed")


def seed_data() -> None:
    """Populate the database with demo data if it is empty (idempotent)."""
    db: Session = SessionLocal()
    try:
        service = FinanceService(db)
        if service.plans.count() > 0:
            logger.info("Seed skipped: data already present.")
            return

        plan = service.create_plan(
            PlanCreate(
                title="Финансовый план на июнь 2026",
                month=6,
                year=2026,
                planned_budget=60000.0,
                description="Демонстрационный месячный бюджет",
            )
        )

        seed_tasks = [
            (TaskCreate(title="Продукты", category=TaskCategory.FOOD,
                        planned_amount=15000.0),
             [(4500.0, "Супермаркет"), (4000.0, "Рынок")]),
            (TaskCreate(title="Транспорт", category=TaskCategory.TRANSPORT,
                        planned_amount=5000.0),
             [(5000.0, "Проездной")]),
            (TaskCreate(title="Развлечения", category=TaskCategory.ENTERTAINMENT,
                        planned_amount=8000.0),
             [(9500.0, "Концерт")]),
            (TaskCreate(title="Курсы", category=TaskCategory.EDUCATION,
                        planned_amount=12000.0),
             []),
            (TaskCreate(title="Накопления", category=TaskCategory.SAVINGS,
                        planned_amount=10000.0),
             [(10000.0, "Вклад")]),
        ]

        for task_data, expenses in seed_tasks:
            task = service.create_task(plan.id, task_data)
            for amount, desc in expenses:
                service.add_expense(
                    task.id,
                    ExpenseCreate(
                        amount=amount,
                        description=desc,
                        expense_date=date(2026, 6, 10),
                    ),
                )

        logger.info("Seed completed: plan #%s with demo tasks/expenses.", plan.id)
    finally:
        db.close()
