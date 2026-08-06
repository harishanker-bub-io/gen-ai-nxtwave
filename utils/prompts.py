from pathlib import Path


def render_prompt(path: Path, **values: str) -> str:
    template = path.read_text(encoding="utf-8")
    return template.format(**values)


def format_lessons(lessons: list[str]) -> str:
    if not lessons:
        return "No recurring lessons yet."
    return "\n".join(f"- {lesson}" for lesson in lessons)
