# backend/tasks/scoring.py

from datetime import date
import holidays

from .models import AlgorithmWeights


# ----------------- Cycles ----------------- #

class CircularDependencyError(Exception):
    pass


def detect_cycles(tasks_by_id):
    """
    Depth-first search to detect circular dependencies.
    Raises CircularDependencyError if a cycle is found
    or if a dependency refers to a missing task ID.
    """
    visited = set()
    stack = set()

    def dfs(task_id):
        if task_id in stack:
            raise CircularDependencyError(
                f"Circular dependency detected at task {task_id}"
            )
        if task_id in visited:
            return

        visited.add(task_id)
        stack.add(task_id)

        task = tasks_by_id.get(task_id, {})
        for dep in task.get("dependencies", []):
            if dep not in tasks_by_id:
                raise CircularDependencyError(
                    f"Task {task_id} depends on missing task ID {dep}"
                )
            dfs(dep)

        stack.remove(task_id)

    for tid in tasks_by_id:
        dfs(tid)


# ----------------- Date helpers ----------------- #

def is_indian_holiday(d: date) -> bool:
    """
    Uses python-holidays to check if given date is an Indian public holiday.
    Works across years (no hard-coding of 2025 etc.).
    """
    try:
        india = holidays.India(years=d.year)
        return d in india
    except Exception:
        # If holidays lib fails for some reason, just treat it as a normal day
        return False


# ----------------- Main scoring logic ----------------- #

def compute_task_score(task, tasks_by_id, strategy="smart_balance", today=None):
    """
    Returns (score, explanation_string).

    Factors:
      - Urgency (due date, weekends, holidays, overdue boost)
      - Importance (1–10)
      - Effort (lower effort => higher score)
      - Dependencies (more deps => slightly higher score via dependency_score)
      - Strategy (fastest_wins, high_impact, deadline_driven, smart_balance)
      - Learning weights for smart_balance via AlgorithmWeights
    """
    if today is None:
        today = date.today()

    # ---- Normalize / guard due date ----
    due_date = task.get("due_date")
    if due_date is None:
        # No due date → treat as low urgency but still scoreable
        days_left = 999
        due_date = today
    else:
        if hasattr(due_date, "isoformat"):
            due_date = due_date.isoformat()
        due_date = date.fromisoformat(due_date)
        days_left = (due_date - today).days

    # ---- Urgency with weekends + holidays + overdue ----
    overdue = days_left < 0

    if overdue:
        # Absolute top urgency for overdue items
        urgency_score = 10.0
    else:
        urgency_score = max(0.0, 10.0 - days_left)

        # Weekends = slightly less urgent (people often don't work)
        if due_date.weekday() in (5, 6):  # 5 = Saturday, 6 = Sunday
            urgency_score *= 0.8

        # Public holidays in India = less urgent
        if is_indian_holiday(due_date):
            urgency_score *= 0.7

    # ---- Effort / Importance / Dependencies ----
    effort = float(task.get("estimated_hours", 1) or 1)
    effort_score = max(1.0, 10.0 - effort)  # small effort => high score

    importance_score = int(task.get("importance", 5) or 5)

    deps = task.get("dependencies", []) or []
    # More dependencies -> slightly higher score because they block others
    dependency_score = min(10.0, len(deps) * 2 + 2)

    # ---- Strategy-based scoring ----
    if strategy == "fastest_wins":
        base_score = (
            effort_score * 0.7 +
            urgency_score * 0.2 +
            importance_score * 0.1
        )

    elif strategy == "high_impact":
        base_score = (
            importance_score * 0.7 +
            urgency_score * 0.2 +
            effort_score * 0.1
        )

    elif strategy == "deadline_driven":
        base_score = (
            urgency_score * 0.7 +
            importance_score * 0.2 +
            effort_score * 0.1
        )

    else:  # smart_balance with learning weights
        weights, _ = AlgorithmWeights.objects.get_or_create(id=1)
        base_score = (
            urgency_score * weights.urgency_weight +
            importance_score * weights.importance_weight +
            effort_score * weights.effort_weight +
            dependency_score * weights.dependency_weight
        )

    # ---- Overdue hard boost ----
    overdue_bonus = 10.0 if overdue else 0.0
    score = base_score + overdue_bonus

    # ---- Explanation string ----
    reason_bits = [
        f"Urgency={round(urgency_score, 2)}",
        f"Importance={importance_score}",
        f"EffortScore={round(effort_score, 2)}",
        f"DependencyScore={round(dependency_score, 2)}",
        f"Strategy '{strategy}' applied",
    ]
    if overdue:
        reason_bits.append("OVERDUE => extra priority boost")

    explanation = ", ".join(reason_bits) + "."

    return round(score, 2), explanation
