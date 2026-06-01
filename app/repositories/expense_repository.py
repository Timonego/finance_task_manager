from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.expense import Expense


class ExpenseRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, expense: Expense) -> Expense:
        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)
        return expense

    def list_by_task(
        self, task_id: int, *, limit: int = 100, offset: int = 0
    ) -> list[Expense]:
        stmt = (
            select(Expense)
            .where(Expense.task_id == task_id)
            .order_by(Expense.expense_date.desc(), Expense.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.scalars(stmt).all())

    def count_by_task(self, task_id: int) -> int:
        return self.db.query(Expense).filter(Expense.task_id == task_id).count()
