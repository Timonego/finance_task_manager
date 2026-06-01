from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.plan import MonthlyPlan


class PlanRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, plan: MonthlyPlan) -> MonthlyPlan:
        self.db.add(plan)
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def get(self, plan_id: int) -> MonthlyPlan | None:
        return self.db.get(MonthlyPlan, plan_id)

    def list(self, limit: int = 100, offset: int = 0) -> list[MonthlyPlan]:
        stmt = (
            select(MonthlyPlan)
            .order_by(MonthlyPlan.year.desc(), MonthlyPlan.month.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self.db.scalars(stmt).all())

    def count(self) -> int:
        return self.db.query(MonthlyPlan).count()

    def update(self, plan: MonthlyPlan) -> MonthlyPlan:
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def delete(self, plan: MonthlyPlan) -> None:
        self.db.delete(plan)
        self.db.commit()
