from __future__ import annotations

from pathlib import Path

from config import AUDIENCE, PROMPTS_DIR
from schemas import TeachingPlan
from utils.llm import TextLLM
from utils.prompts import format_lessons, render_prompt


class GeneratorAgent:
    def __init__(
        self,
        llm: TextLLM,
        prompt_path: Path | None = None,
    ):
        self.llm = llm
        self.prompt_path = prompt_path or PROMPTS_DIR / "generator.txt"

    def generate(
        self,
        topic: str,
        audience: str,
        plan: TeachingPlan,
        memory_lessons: list[str] | None = None,
        feedback: list[str] | None = None,
        attempt: int = 1,
    ) -> str:
        feedback_text = "No retry feedback. This is the first attempt."
        if feedback:
            feedback_text = "\n".join(f"- {item}" for item in feedback)
        prompt = render_prompt(
            self.prompt_path,
            topic=topic,
            audience=audience,
            plan=plan.model_dump_json(indent=2),
            memory_lessons=format_lessons(memory_lessons or []),
            feedback=feedback_text,
        )
        return self.llm.generate_text(prompt).strip()
