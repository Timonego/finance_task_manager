from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import TaskCategory, TaskStatus
from app.models.task import Task


class TaskRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, task: Task) -> Task:
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get(self, task_id: int) -> Task | None:
        return self.db.get(Task, task_id)

    def list_by_plan(
        self,
        plan_id: int,
        *,
        category: TaskCategory | None = None,
        status: TaskStatus | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Task]:
        stmt = select(Task).where(Task.plan_id == plan_id)
        if category is not None:
            stmt = stmt.where(Task.category == category)
        if status is not None:
            stmt = stmt.where(Task.status == status)
        stmt = stmt.order_by(Task.id).limit(limit).offset(offset)
        return list(self.db.scalars(stmt).all())

    def count_by_plan(
        self,
        plan_id: int,
        *,
        category: TaskCategory | None = None,
        status: TaskStatus | None = None,
    ) -> int:
        query = self.db.query(Task).filter(Task.plan_id == plan_id)
        if category is not None:
            query = query.filter(Task.category == category)
        if status is not None:
            query = query.filter(Task.status == status)
        return query.count()

    def update(self, task: Task) -> Task:
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, task: Task) -> None:
        self.db.delete(task)
        self.db.commit()
