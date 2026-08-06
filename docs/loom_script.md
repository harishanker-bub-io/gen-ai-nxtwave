# Loom Script: 15-20 Minutes

## 1. Context and target (1 minute)

State the assignment: create a beginner lesson for a learner starting from zero, then make the system judge whether the lesson is good enough to ship. Name the topic: Introduction to RAG.

## 2. Repository tour (2 minutes)

Show `README.md`, the prompt files, `references/rag_facts.md`, the agent modules, `graph/workflow.py`, the validators, and output folders. Point out that prompts are files and that generated artifacts are structured JSON plus Markdown.

## 3. State machine (3 minutes)

Open `graph/state.py` and `graph/workflow.py`. Explain the planner, generator, evaluator, conditional router, deterministic feedback, and finalization. Emphasize `MAX_RETRIES = 2`, the append-only rejection log, and the best-attempt fallback.

## 4. Evaluator deep dive (3 minutes)

Open `agents/evaluator.py` and `utils/validator.py`. Explain the eight LLM checks, the approved facts boundary, and the hard Python checks. Show that the Python code recomputes the final verdict instead of trusting a model aggregate.

## 5. Real generation (4 minutes)

Run:

```powershell
python app.py --topic "Introduction to RAG"
```

With a local `.env` key configured, show the generated lesson, the evaluator verdict, and the structured rejection log. If the first attempt fails, point to the feedback and the next attempt. Run the command a second time and open `memory/memory.json` to show recurring failed check counts and the memory lessons used in the second run.

## 6. Trade-offs and close (2 minutes)

Explain why the design uses a hybrid evaluator, a small approved fact set, deterministic feedback, and a bounded loop. Mention limitations: no live web retrieval, heuristic Markdown checks, model variability, and no human approval node.
