from __future__ import annotations

from schemas import CheckResult, TeachingPlan
from utils.metrics import (
    average_sentence_length,
    contains_phrase,
    count_quiz_questions,
    extract_h2_headings,
    has_answer_key,
    normalize_heading,
    word_count,
)


MIN_WORDS = 500
MIN_H2_HEADINGS = 5
MAX_AVERAGE_SENTENCE_LENGTH = 20.0


def _check(check_id: str, passed: bool, reason: str) -> CheckResult:
    return CheckResult(check_id=check_id, passed=passed, reason=reason)


def validate_lesson(lesson: str, plan: TeachingPlan) -> list[CheckResult]:
    headings = extract_h2_headings(lesson)
    normalized_headings = {normalize_heading(heading) for heading in headings}
    missing_sections = [
        section.title
        for section in plan.sections
        if normalize_heading(section.title) not in normalized_headings
    ]
    words = word_count(lesson)
    average_length = average_sentence_length(lesson)
    quiz_questions = count_quiz_questions(lesson)

    return [
        _check(
            "minimum_word_count",
            words >= MIN_WORDS,
            f"Lesson has {words} words; it needs at least {MIN_WORDS}.",
        ),
        _check(
            "minimum_h2_headings",
            len(headings) >= MIN_H2_HEADINGS,
            f"Lesson has {len(headings)} level-two headings; it needs at least {MIN_H2_HEADINGS}.",
        ),
        _check(
            "has_summary",
            any("summary" in normalize_heading(heading) for heading in headings),
            "A level-two Summary heading is required.",
        ),
        _check(
            "has_quiz",
            any("quiz" in normalize_heading(heading) for heading in headings),
            "A level-two Quiz heading is required.",
        ),
        _check(
            "covers_definition_phrase",
            contains_phrase(lesson, "What is"),
            "The lesson must explicitly use a What is explanation.",
        ),
        _check(
            "contains_example",
            contains_phrase(lesson, "Example"),
            "The lesson must include the word Example and a concrete example.",
        ),
        _check(
            "quiz_has_questions",
            quiz_questions >= 3,
            f"The Quiz section has {quiz_questions} questions; it needs at least 3.",
        ),
        _check(
            "quiz_has_answer_key",
            has_answer_key(lesson),
            "The Quiz section must include an Answer Key or Answers heading.",
        ),
        _check(
            "average_sentence_length",
            0 < average_length < MAX_AVERAGE_SENTENCE_LENGTH,
            f"Average sentence length is {average_length:.1f} words; it must be below {MAX_AVERAGE_SENTENCE_LENGTH:.0f}.",
        ),
        _check(
            "planned_sections_present",
            not missing_sections,
            "All planned sections are present."
            if not missing_sections
            else "Missing planned headings: " + ", ".join(missing_sections),
        ),
    ]
