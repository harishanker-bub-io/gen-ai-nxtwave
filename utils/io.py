from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any


RUN_PATTERN = re.compile(r"run_(\d+)\.json$")


def next_run_number(logs_dir: Path) -> int:
    numbers = []
    if logs_dir.exists():
        for path in logs_dir.glob("run_*.json"):
            match = RUN_PATTERN.search(path.name)
            if match:
                numbers.append(int(match.group(1)))
    return max(numbers, default=0) + 1


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.stem}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            json.dump(payload, temporary_file, indent=2, ensure_ascii=True)
            temporary_file.write("\n")
            temporary_path = temporary_file.name
        os.replace(temporary_path, path)
    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.unlink(temporary_path)


def save_lesson(path: Path, lesson: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(lesson.rstrip() + "\n", encoding="utf-8")


def print_run_summary(
    result: dict[str, Any],
    log_path: Path,
    lesson_path: Path,
    memory_warning: str | None = None,
) -> None:
    print(f"Final status: {result.get('final_status', 'unknown')}")
    print(f"Attempts: {result.get('attempts', 0)}")
    print(f"Selected attempt: {result.get('selected_attempt', 0)}")
    for entry in result.get("rejection_log", []):
        status = "PASS" if entry.get("overall_pass") else "FAIL"
        print(f"Attempt {entry.get('attempt')}: {status}")
        for check in entry.get("failed_checks", []):
            print(f"  - {check.get('check_id')}: {check.get('reason')}")
        for change in entry.get("changes_from_previous_attempt", []):
            print(f"  feedback: {change}")
    print(f"Lesson: {lesson_path}")
    print(f"Rejection log: {log_path}")
    if memory_warning:
        print(f"Memory warning: {memory_warning}")
