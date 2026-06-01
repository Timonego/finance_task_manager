from pydantic import BaseModel


class MonthStats(BaseModel):
    plan_id: int
    total_planned: float
    total_actual: float
    remaining_budget: float
    overspent_amount: float
    completion_percentage: float


class CategoryStat(BaseModel):
    planned: float
    actual: float


class CategoryStats(BaseModel):
    plan_id: int
    categories: dict[str, CategoryStat]
