from __future__ import annotations

from collections.abc import Callable
from typing import Any, Protocol

from config import MAX_RETRIES
from graph.state import LessonState
from schemas import EvaluationResult, TeachingPlan
from agents.feedback import build_feedback
from langgraph.graph import END, StateGraph


class PlannerService(Protocol):
    def plan(
        self, topic: str, audience: str, memory_lessons: list[str]
    ) -> TeachingPlan:
        ...


class GeneratorService(Protocol):
    def generate(
        self,
        topic: str,
        audience: str,
        plan: TeachingPlan,
        facts: str,
        memory_lessons: list[str],
        feedback: list[str],
        attempt: int,
    ) -> str:
        ...


class EvaluatorService(Protocol):
    def evaluate(
        self,
        topic: str,
        audience: str,
        lesson: str,
        plan: TeachingPlan,
        facts: str,
    ) -> EvaluationResult:
        ...


FeedbackBuilder = Callable[[EvaluationResult], list[str]]


def _evaluation_dict(evaluation: EvaluationResult) -> dict[str, Any]:
    return evaluation.model_dump(mode="json")


def _is_better_attempt(
    candidate: EvaluationResult,
    current_best: EvaluationResult | None,
) -> bool:
    if current_best is None:
        return True
    if candidate.overall_pass and not current_best.overall_pass:
        return True
    if current_best.overall_pass and not candidate.overall_pass:
        return False
    if candidate.passed_count != current_best.passed_count:
        return candidate.passed_count > current_best.passed_count
    return candidate.deterministic_score > current_best.deterministic_score


def build_graph(
    planner: PlannerService,
    generator: GeneratorService,
    evaluator: EvaluatorService,
    feedback_builder: FeedbackBuilder = build_feedback,
    max_retries: int = MAX_RETRIES,
):
    def planner_node(state: LessonState) -> dict[str, Any]:
        plan = planner.plan(
            state["topic"],
            state["audience"],
            state.get("memory_lessons", []),
        )
        return {"plan": plan}

    def generator_node(state: LessonState) -> dict[str, Any]:
        attempt = state.get("attempt", 0) + 1
        lesson = generator.generate(
            topic=state["topic"],
            audience=state["audience"],
            plan=state["plan"],
            facts=state.get("facts", ""),
            memory_lessons=state.get("memory_lessons", []),
            feedback=state.get("feedback", []),
            attempt=attempt,
        )
        return {"lesson": lesson, "attempt": attempt}

    def evaluator_node(state: LessonState) -> dict[str, Any]:
        evaluation = evaluator.evaluate(
            topic=state["topic"],
            audience=state["audience"],
            lesson=state["lesson"],
            plan=state["plan"],
            facts=state.get("facts", ""),
        )
        failed_checks = evaluation.failed_checks
        current_failed_ids = {check.check_id for check in failed_checks}
        previous_failed_ids = set(state.get("previous_failed_ids", []))
        resolved_failures = sorted(previous_failed_ids - current_failed_ids)
        newly_introduced = sorted(current_failed_ids - previous_failed_ids)
        attempt = state["attempt"]
        feedback_used = list(state.get("feedback", []))
        entry = {
            "attempt": attempt,
            "status": "passed" if evaluation.overall_pass else "rejected",
            "overall_pass": evaluation.overall_pass,
            "passed_count": evaluation.passed_count,
            "total_checks": evaluation.total_checks,
            "failed_checks": [check.model_dump(mode="json") for check in failed_checks],
            "feedback_issued": feedback_used,
            "changes_from_previous_attempt": feedback_used,
            "resolved_failures": resolved_failures,
            "newly_introduced_failures": newly_introduced if attempt > 1 else [],
        }
        history_entry = {
            **entry,
            "evaluation": _evaluation_dict(evaluation),
        }
        history = [*state.get("attempt_history", []), history_entry]
        current_best = state.get("best_evaluation")
        updates: dict[str, Any] = {
            "evaluation": evaluation,
            "previous_failed_ids": sorted(current_failed_ids),
            "attempt_history": history,
            "rejection_log": [entry],
        }
        if _is_better_attempt(evaluation, current_best):
            updates.update(
                {
                    "best_lesson": state["lesson"],
                    "best_evaluation": evaluation,
                    "best_attempt": attempt,
                }
            )
        return updates

    def feedback_node(state: LessonState) -> dict[str, Any]:
        return {"feedback": feedback_builder(state["evaluation"])}

    def route_after_evaluation(state: LessonState) -> str:
        evaluation = state["evaluation"]
        if evaluation.overall_pass:
            return "finalize"
        if state["attempt"] >= max_retries + 1:
            return "finalize"
        return "feedback"

    def finalize_node(state: LessonState) -> dict[str, Any]:
        evaluation = state["evaluation"]
        if evaluation.overall_pass:
            selected_lesson = state["lesson"]
            selected_evaluation = evaluation
            selected_attempt = state["attempt"]
            final_status = "passed"
        else:
            selected_lesson = state.get("best_lesson", state["lesson"])
            selected_evaluation = state.get("best_evaluation", evaluation)
            selected_attempt = state.get("best_attempt", state["attempt"])
            final_status = "max_retries_reached"

        return {
            "lesson": selected_lesson,
            "evaluation": selected_evaluation,
            "selected_attempt": selected_attempt,
            "retry_count": max(state["attempt"] - 1, 0),
            "final_status": final_status,
        }

    graph = StateGraph(LessonState)
    graph.add_node("planner", planner_node)
    graph.add_node("generator", generator_node)
    graph.add_node("evaluator", evaluator_node)
    graph.add_node("feedback", feedback_node)
    graph.add_node("finalize", finalize_node)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "generator")
    graph.add_edge("generator", "evaluator")
    graph.add_conditional_edges(
        "evaluator",
        route_after_evaluation,
        {"feedback": "feedback", "finalize": "finalize"},
    )
    graph.add_edge("feedback", "generator")
    graph.add_edge("finalize", END)
    return graph.compile()
