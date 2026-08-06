from __future__ import annotations

import json
from collections.abc import Iterable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import MAX_MEMORY_LESSONS, MAX_MEMORY_PROMPT_CHARS, MEMORY_PATH
from schemas import CheckResult


MEMORY_LESSONS = {
    "accurate_grounded": "Keep every factual claim accurate and avoid unsupported statements.",
    "beginner_language": "Prefer short sentences and explain ideas as if the learner is starting from zero.",
    "teaches_by_example": "Always include one concrete example that shows the steps, not only a definition.",
    "jargon_explained": "Define each technical word in simple language before using it.",
    "covers_definition": "State a plain-language definition near the beginning.",
    "covers_why": "Explain the problem the topic solves and why the learner should care.",
    "covers_workflow": "Teach the complete workflow in order, with the role of each step.",
    "logical_flow": "Make each section prepare the learner for the next section.",
    "minimum_word_count": "Add useful explanations instead of stopping after a short overview.",
    "minimum_h2_headings": "Organize the lesson with enough clear level-two headings.",
    "has_summary": "Always finish with a short Summary section.",
    "has_quiz": "Always finish the teaching content with a Quiz section.",
    "covers_definition_phrase": "Use an explicit What is explanation.",
    "contains_example": "Label and explain a concrete Example.",
    "quiz_has_questions": "Include at least three actual questions in the Quiz section.",
    "quiz_has_answer_key": "Include an Answer Key for the quiz.",
    "average_sentence_length": "Keep sentences short and focused on one idea.",
    "planned_sections_present": "Preserve every planned section as a level-two heading.",
}


class MemoryStore:
    def __init__(self, path: Path = MEMORY_PATH):
        self.path = path
        self.last_warning: str | None = None

    def load(self) -> dict[str, Any]:
        self.last_warning = None
        if not self.path.exists():
            return {"version": 1, "failures": {}}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or not isinstance(data.get("failures"), dict):
                raise ValueError("memory file must contain a failures object")
            failures = {
                str(check_id): record
                for check_id, record in data["failures"].items()
                if isinstance(record, dict)
            }
            if len(failures) != len(data["failures"]):
                raise ValueError("memory failure records must be objects")
            return {"version": 1, "failures": failures}
        except (OSError, json.JSONDecodeError, ValueError) as error:
            self.last_warning = f"Could not read memory file; using an empty store: {error}"
            return {"version": 1, "failures": {}}

    def save(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(data, indent=2, ensure_ascii=True) + "\n",
            encoding="utf-8",
        )

    def top_lessons(
        self,
        limit: int = MAX_MEMORY_LESSONS,
        max_chars: int = MAX_MEMORY_PROMPT_CHARS,
    ) -> list[str]:
        data = self.load()
        records = sorted(
            data["failures"].items(),
            key=lambda item: (-int(item[1].get("count", 0)), item[0]),
        )
        lessons: list[str] = []
        total_chars = 0
        for check_id, record in records:
            if len(lessons) >= limit:
                break
            lesson = str(record.get("lesson") or MEMORY_LESSONS.get(check_id, "Review this quality check."))
            formatted = f"{check_id}: {lesson}"
            if total_chars + len(formatted) + (1 if lessons else 0) > max_chars:
                break
            lessons.append(formatted)
            total_chars += len(formatted) + (1 if lessons else 0)
        return lessons

    def record_failures(
        self,
        checks: Iterable[CheckResult | dict[str, Any]],
        run_id: str = "unknown",
    ) -> dict[str, Any]:
        data = self.load()
        unique: dict[str, str] = {}
        for check in checks:
            if isinstance(check, CheckResult):
                check_id = check.check_id
                reason = check.reason
            else:
                check_id = str(check.get("check_id", "unknown"))
                reason = str(check.get("reason", ""))
            if check_id not in unique:
                unique[check_id] = reason

        timestamp = datetime.now(timezone.utc).isoformat()
        for check_id, reason in unique.items():
            record = data["failures"].setdefault(
                check_id,
                {
                    "count": 0,
                    "lesson": MEMORY_LESSONS.get(check_id, "Review this quality check."),
                    "last_seen": None,
                    "last_reason": "",
                    "last_run": None,
                },
            )
            record["count"] = int(record.get("count", 0)) + 1
            record["last_seen"] = timestamp
            record["last_reason"] = reason
            record["last_run"] = run_id

        self.save(data)
        return data

    def record_rejections(
        self,
        rejection_log: Iterable[dict[str, Any]],
        run_id: str = "unknown",
    ) -> dict[str, Any]:
        failed_checks: list[dict[str, Any]] = []
        for entry in rejection_log:
            failed_checks.extend(entry.get("failed_checks", []))
        return self.record_failures(failed_checks, run_id=run_id)
