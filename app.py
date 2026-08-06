import argparse
from datetime import datetime, timezone
from typing import cast

from agents.evaluator import EvaluatorAgent
from agents.generator import GeneratorAgent
from agents.planner import PlannerAgent
from config import (
    AUDIENCE,
    GEMINI_API_KEY,
    LOGS_DIR,
    MAX_RETRIES,
    MEMORY_PATH,
    OUTPUTS_DIR,
)
from graph.state import LessonState
from graph.workflow import build_graph
from memory.store import MemoryStore
from utils.io import next_run_number, print_run_summary, save_lesson, write_json_atomic
from utils.llm import GeminiClient

def _build_services():
    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. Add it to .env before running the application."
        )
    client = GeminiClient()
    return PlannerAgent(client), GeneratorAgent(client), EvaluatorAgent(client)


def run_application(topic: str) -> int:
    memory = MemoryStore(MEMORY_PATH)
    memory_lessons = memory.top_lessons()
    planner, generator, evaluator = _build_services()
    graph = build_graph(planner, generator, evaluator, max_retries=MAX_RETRIES)

    result = graph.invoke(
        cast(
            LessonState,
            {
                "topic": topic,
                "audience": AUDIENCE,
                "memory_lessons": memory_lessons,
                "feedback": [],
                "max_retries": MAX_RETRIES,
                "rejection_log": [],
            },
        )
    )

    run_number = next_run_number(LOGS_DIR)
    run_id = f"run_{run_number:03d}"
    memory.record_rejections(result.get("rejection_log", []), run_id=run_id)
    log_path = LOGS_DIR / f"{run_id}.json"
    lesson_path = OUTPUTS_DIR / f"lesson_{run_id}.md"
    final_evaluation = result["evaluation"].model_dump(mode="json")
    record = {
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "mode": "gemini",
        "topic": topic,
        "final_status": result["final_status"],
        "attempts": result.get("attempt", 0),
        "selected_attempt": result.get("selected_attempt", 0),
        "memory_lessons_used": memory_lessons,
        "final_evaluation": final_evaluation,
        "attempt_history": result.get("attempt_history", []),
        "rejection_log": result.get("rejection_log", []),
        "lesson_output": str(lesson_path),
    }
    write_json_atomic(log_path, record)
    save_lesson(lesson_path, result["lesson"])
    print_run_summary(record, log_path, lesson_path, memory.last_warning)
    return 0 if result["final_status"] == "passed" else 1


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate and evaluate a beginner lesson for any topic."
    )
    parser.add_argument(
        "--topic",
        default="Introduction to RAG",
        help="Lesson topic. RAG is only an example; any topic works.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        return run_application(args.topic)
    except Exception as error:
        print(f"Run failed: {error}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
