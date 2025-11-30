from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Dict, List, Set, Any


@dataclass
class ScoredTask:
    task: Dict[str, Any]
    score: float
    explanation: str


def days_until(d: date | None) -> int | None:
    if not d:
        return None
    today = date.today()
    return (d - today).days


def detect_cycle(task_ids: List[int], deps_map: Dict[int, List[int]]) -> bool:
    visiting: Set[int] = set()
    visited: Set[int] = set()

    def dfs(node: int) -> bool:
        if node in visiting:
            return True
        if node in visited:
            return False
        visiting.add(node)
        for child in deps_map.get(node, []):
            if dfs(child):
                return True
        visiting.remove(node)
        visited.add(node)
        return False

    return any(dfs(tid) for tid in task_ids)


def score_task(task: Dict[str, Any], deps_count: int,
               strategy: str = "smart") -> ScoredTask:
    """Compute a priority score.

    Strategies:
    - fastest: prioritize low effort
    - impact: prioritize importance
    - deadline: prioritize urgency
    - smart: balance all factors
    """
    importance = task.get("importance") or 0
    effort = float(task.get("estimated_hours") or 0.0)
    due = task.get("due_date")
    urgency_weight = 0.0
    explanation_parts: List[str] = []

    # urgency
    if due:
        try:
            days = days_until(due)
            if days is not None:
                if days < 0:
                    urgency_weight = 10.0
                    explanation_parts.append("past due")
                elif days == 0:
                    urgency_weight = 9.0
                    explanation_parts.append("due today")
                elif days <= 3:
                    urgency_weight = 7.0
                    explanation_parts.append(f"due in {days} days")
                else:
                    urgency_weight = max(0.0, 5.0 - days * 0.1)
        except Exception:
            pass

    # effort: smaller is better
    effort_factor = 0.0 if effort <= 0 else max(0.0, 5.0 - effort)

    # dependency factor
    dep_factor = float(deps_count)

    if strategy == "fastest":
        score = effort_factor * 2 + importance * 0.5
        explanation_parts.append("fastest-wins strategy")
    elif strategy == "impact":
        score = importance * 2 + dep_factor
        explanation_parts.append("high-impact strategy")
    elif strategy == "deadline":
        score = urgency_weight * 2 + importance * 0.5
        explanation_parts.append("deadline-driven strategy")
    else:  # smart
        score = urgency_weight * 1.2 + importance * 1.5 + effort_factor + dep_factor * 1.3
        explanation_parts.append("smart balance of urgency, impact, effort, dependencies")

    explanation = ", ".join(explanation_parts) or "no special factors"
    return ScoredTask(task=task, score=score, explanation=explanation)

