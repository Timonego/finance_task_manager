from app.models.enums import TaskStatus


def compute_task_status(actual_amount: float, planned_amount: float) -> TaskStatus:
    """Derive a task status from spent vs. planned amounts.

    Rules:
        actual == 0                -> planned
        0 < actual < planned       -> in_progress
        actual == planned          -> completed
        actual > planned           -> exceeded
    """
    if actual_amount <= 0:
        return TaskStatus.PLANNED
    if actual_amount < planned_amount:
        return TaskStatus.IN_PROGRESS
    if actual_amount == planned_amount:
        return TaskStatus.COMPLETED
    return TaskStatus.EXCEEDED


def completion_percentage(total_actual: float, planned_budget: float) -> float:
    """Percentage of the planned budget already spent (rounded to 2 decimals)."""
    if planned_budget <= 0:
        return 0.0
    return round((total_actual / planned_budget) * 100, 2)


def remaining_budget(planned_budget: float, total_actual: float) -> float:
    return round(planned_budget - total_actual, 2)


def overspent_amount(planned_budget: float, total_actual: float) -> float:
    """How much the spending exceeds the budget (0 if within budget)."""
    return round(max(0.0, total_actual - planned_budget), 2)
