from __future__ import annotations

import operator
from typing import Annotated, Any, NotRequired, Required, TypedDict

from schemas import EvaluationResult, TeachingPlan


class LessonState(TypedDict):
    topic: Required[str]
    audience: Required[str]
    memory_lessons: Required[list[str]]
    plan: Required[TeachingPlan]
    lesson: Required[str]
    attempt: Required[int]
    feedback: Required[list[str]]
    evaluation: Required[EvaluationResult]
    rejection_log: Annotated[list[dict[str, Any]], operator.add]
    max_retries: NotRequired[int]
    retry_count: NotRequired[int]
    best_lesson: NotRequired[str]
    best_evaluation: NotRequired[EvaluationResult]
    best_attempt: NotRequired[int]
    selected_attempt: NotRequired[int]
    final_status: NotRequired[str]
    previous_failed_ids: NotRequired[list[str]]
    attempt_history: NotRequired[list[dict[str, Any]]]
