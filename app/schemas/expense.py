from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class ExpenseBase(BaseModel):
    amount: float = Field(..., gt=0)
    description: str | None = Field(default=None, max_length=500)
    expense_date: date | None = None


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    amount: float
    description: str | None
    expense_date: date
