from __future__ import annotations

from pydantic import BaseModel, Field


LLM_CHECK_IDS = (
    "accurate_grounded",
    "beginner_language",
    "teaches_by_example",
    "jargon_explained",
    "covers_definition",
    "covers_why",
    "covers_workflow",
    "logical_flow",
)


class CheckResult(BaseModel):
    check_id: str
    passed: bool
    reason: str


class PlanSection(BaseModel):
    title: str
    purpose: str
    key_points: list[str] = Field(default_factory=list)
    key_terms: list[str] = Field(default_factory=list)
    requires_example: bool = False
    requires_quiz: bool = False


class TeachingPlan(BaseModel):
    topic: str
    learner_profile: str
    learning_objectives: list[str] = Field(default_factory=list)
    sections: list[PlanSection] = Field(min_length=5, max_length=8)
    required_elements: list[str] = Field(default_factory=list)


class LLMEvaluationPayload(BaseModel):
    checks: list[CheckResult]
    summary: str = ""


class EvaluationResult(BaseModel):
    llm_checks: list[CheckResult]
    deterministic_checks: list[CheckResult]
    overall_pass: bool
    passed_count: int
    total_checks: int
    score: float
    summary: str = ""

    @property
    def failed_checks(self) -> list[CheckResult]:
        return [
            check
            for check in [*self.llm_checks, *self.deterministic_checks]
            if not check.passed
        ]

    @property
    def deterministic_score(self) -> float:
        if not self.deterministic_checks:
            return 0.0
        return sum(check.passed for check in self.deterministic_checks) / len(
            self.deterministic_checks
        )
