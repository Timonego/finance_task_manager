from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import TaskCategory, TaskStatus


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    category: TaskCategory = TaskCategory.OTHER
    planned_amount: float = Field(..., gt=0)


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    category: TaskCategory | None = None
    planned_amount: float | None = Field(default=None, gt=0)


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    plan_id: int
    title: str
    category: TaskCategory
    planned_amount: float
    actual_amount: float
    status: TaskStatus
