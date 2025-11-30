from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .scoring import score_task, detect_cycle


def parse_date(value: str | None):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value).date()
    except Exception:
        return None


def normalize_tasks(raw_tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    tasks: List[Dict[str, Any]] = []
    for idx, t in enumerate(raw_tasks):
        task = {
            "id": t.get("id", idx + 1),
            "title": t.get("title") or f"Task {idx + 1}",
            "due_date": parse_date(t.get("due_date")),
            "estimated_hours": t.get("estimated_hours") or 0,
            "importance": t.get("importance") or 0,
            "dependencies": t.get("dependencies") or [],
        }
        tasks.append(task)
    return tasks


@api_view(["POST"])
def analyze_tasks(request):
    strategy = request.query_params.get("strategy", "smart")
    raw_tasks = request.data if isinstance(request.data, list) else request.data.get("tasks", [])
    if not isinstance(raw_tasks, list):
        return Response({"error": "Expected a list of tasks."},
                        status=status.HTTP_400_BAD_REQUEST)

    tasks = normalize_tasks(raw_tasks)

    # build dependency map and detect cycles
    deps_map = {t["id"]: t["dependencies"] for t in tasks}
    if detect_cycle([t["id"] for t in tasks], deps_map):
        return Response({"error": "Circular dependency detected."},
                        status=status.HTTP_400_BAD_REQUEST)

    id_to_index = {t["id"]: i for i, t in enumerate(tasks)}
    # pre-compute dependents count (how many tasks depend on this one)
    dep_counts = {t["id"]: 0 for t in tasks}
    for t in tasks:
        for dep_id in t["dependencies"]:
            if dep_id in dep_counts:
                dep_counts[dep_id] += 1

    scored = []
    for t in tasks:
        st = score_task(t, deps_count=dep_counts.get(t["id"], 0), strategy=strategy)
        scored.append({
            **t,
            "score": round(st.score, 2),
            "explanation": st.explanation,
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return Response(scored)


@api_view(["GET"])
def suggest_tasks(request):
    strategy = request.query_params.get("strategy", "smart")
    # In a real app, you would load from DB; here we'll expect tasks in query for demo
    return Response(
        {
            "message": "Use POST /api/tasks/analyze/ with your tasks, "
                       "then take the top 3 on the frontend as suggestions."
        },
        status=status.HTTP_200_OK,
    )

