from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict

from schemas import EvaluationResult, TeachingPlan


class LessonState(TypedDict, total=False):
    topic: str
    audience: str
    facts: str
    memory_lessons: list[str]
    plan: TeachingPlan
    lesson: str
    attempt: int
    max_retries: int
    retry_count: int
    feedback: list[str]
    evaluation: EvaluationResult
    best_lesson: str
    best_evaluation: EvaluationResult
    best_attempt: int
    selected_attempt: int
    final_status: str
    previous_failed_ids: list[str]
    attempt_history: list[dict[str, Any]]
    rejection_log: Annotated[list[dict[str, Any]], operator.add]
