from __future__ import annotations

from pathlib import Path

from config import AUDIENCE, PROMPTS_DIR
from schemas import TeachingPlan
from utils.llm import StructuredLLM
from utils.prompts import format_lessons, render_prompt


class PlannerAgent:
    def __init__(
        self,
        llm: StructuredLLM,
        prompt_path: Path | None = None,
    ):
        self.llm = llm
        self.prompt_path = prompt_path or PROMPTS_DIR / "planner.txt"

    def plan(
        self,
        topic: str,
        audience: str = AUDIENCE,
        memory_lessons: list[str] | None = None,
    ) -> TeachingPlan:
        prompt = render_prompt(
            self.prompt_path,
            topic=topic,
            audience=audience,
            memory_lessons=format_lessons(memory_lessons or []),
        )
        result = self.llm.generate_structured(prompt, TeachingPlan)
        return result if isinstance(result, TeachingPlan) else TeachingPlan.model_validate(result)

    def run(
        self,
        topic: str,
        audience: str = AUDIENCE,
        memory_lessons: list[str] | None = None,
    ) -> TeachingPlan:
        return self.plan(topic, audience, memory_lessons)
