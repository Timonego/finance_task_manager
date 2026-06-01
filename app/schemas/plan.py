from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PlanBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    month: int = Field(..., ge=1, le=12)
    year: int = Field(..., ge=2025)
    planned_budget: float = Field(..., gt=0)
    description: str | None = Field(default=None, max_length=1000)


class PlanCreate(PlanBase):
    pass


class PlanUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    month: int | None = Field(default=None, ge=1, le=12)
    year: int | None = Field(default=None, ge=2025)
    planned_budget: float | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=1000)


class PlanRead(PlanBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
