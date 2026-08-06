from __future__ import annotations

from collections.abc import Iterable

from schemas import CheckResult, EvaluationResult


CHECK_INSTRUCTIONS = {
    "accurate_grounded": "Remove claims that are not supported by the approved RAG facts and explain the topic using those facts.",
    "beginner_language": "Replace difficult wording with short, familiar sentences for a learner starting from zero.",
    "teaches_by_example": "Add one concrete step-by-step example that shows the topic in a realistic learner situation.",
    "jargon_explained": "Define every technical term in simple words before using it again.",
    "covers_definition": "Add a clear definition of the topic near the beginning.",
    "covers_why": "Explain why the topic matters and what problem it helps solve.",
    "covers_workflow": "Describe the complete workflow in the correct order.",
    "logical_flow": "Reorder or connect the sections so each idea prepares the learner for the next one.",
    "minimum_word_count": "Expand the lesson with useful explanations and examples until it reaches the minimum length.",
    "minimum_h2_headings": "Use at least five level-two headings to organize the lesson.",
    "has_summary": "Add a level-two Summary section that recaps the main ideas.",
    "has_quiz": "Add a level-two Quiz section at the end of the lesson.",
    "covers_definition_phrase": "Use an explicit What is explanation for the topic.",
    "contains_example": "Add the word Example in a heading or label and include a concrete example.",
    "quiz_has_questions": "Add at least three real questions to the Quiz section.",
    "quiz_has_answer_key": "Add an Answer Key or Answers heading with answers to the quiz.",
    "average_sentence_length": "Split long sentences into shorter sentences with one idea at a time.",
    "planned_sections_present": "Restore every planned section as a level-two heading without removing sections that passed.",
}


def _as_failed_checks(
    evaluation_or_checks: EvaluationResult | Iterable[CheckResult],
) -> list[CheckResult]:
    if isinstance(evaluation_or_checks, EvaluationResult):
        return evaluation_or_checks.failed_checks
    return [check for check in evaluation_or_checks if not check.passed]


def build_feedback(
    evaluation_or_checks: EvaluationResult | Iterable[CheckResult],
) -> list[str]:
    failed_checks = _as_failed_checks(evaluation_or_checks)
    feedback = []
    for check in failed_checks:
        instruction = CHECK_INSTRUCTIONS.get(
            check.check_id,
            "Address the failed check while preserving the lesson's accurate content.",
        )
        feedback.append(
            f"Improve the lesson by [{check.check_id}]: {instruction} Reason: {check.reason}"
        )
    feedback.append("Do not change sections that already passed.")
    return feedback
