from __future__ import annotations

from pathlib import Path

from config import AUDIENCE, PROMPTS_DIR
from schemas import (
    CheckResult,
    EvaluationResult,
    LLMEvaluationPayload,
    LLM_CHECK_IDS,
    TeachingPlan,
)
from utils.llm import StructuredLLM
from utils.prompts import render_prompt
from utils.validator import validate_lesson


class EvaluatorAgent:
    def __init__(
        self,
        llm: StructuredLLM,
        prompt_path: Path | None = None,
    ):
        self.llm = llm
        self.prompt_path = prompt_path or PROMPTS_DIR / "evaluator.txt"

    def evaluate(
        self,
        topic: str,
        audience: str,
        lesson: str,
        plan: TeachingPlan,
    ) -> EvaluationResult:
        prompt = render_prompt(
            self.prompt_path,
            topic=topic,
            audience=audience,
            plan=plan.model_dump_json(indent=2),
            lesson=lesson,
        )
        payload = self.llm.generate_structured(prompt, LLMEvaluationPayload)
        if not isinstance(payload, LLMEvaluationPayload):
            payload = LLMEvaluationPayload.model_validate(payload)

        llm_checks = self._complete_llm_checks(payload.checks)
        deterministic_checks = validate_lesson(lesson, plan)
        all_checks = [*llm_checks, *deterministic_checks]
        passed_count = sum(check.passed for check in all_checks)
        total_checks = len(all_checks)
        return EvaluationResult(
            llm_checks=llm_checks,
            deterministic_checks=deterministic_checks,
            overall_pass=passed_count == total_checks,
            passed_count=passed_count,
            total_checks=total_checks,
            score=passed_count / total_checks if total_checks else 0.0,
            summary=payload.summary,
        )

    @staticmethod
    def _complete_llm_checks(checks: list[CheckResult]) -> list[CheckResult]:
        by_id = {check.check_id: check for check in checks}
        completed: list[CheckResult] = []
        for check_id in LLM_CHECK_IDS:
            check = by_id.get(check_id)
            if check is None:
                check = CheckResult(
                    check_id=check_id,
                    passed=False,
                    reason="The evaluator did not return this required check.",
                )
            completed.append(check)
        return completed
