# Self-Evaluating Lesson Generator

This project generates a beginner lesson for any topic, judges it against an eight-check LLM rubric plus deterministic Python checks, and retries failed lessons up to two times.

The important output is not only the lesson. Every attempt is recorded with the failed checks, reasons, feedback sent to the next attempt, and failures that were resolved. A small JSON memory stores recurring check failures across runs.

## Architecture

```mermaid
flowchart LR
	A[Topic and memory] --> B[Planner]
	B --> C[Generator]
	C --> D[Hybrid evaluator]
	D --> E{All checks pass?}
	E -->|Yes| F[Finalize passing lesson]
	E -->|No and retries remain| G[Deterministic feedback]
	G --> C
	E -->|No retries left| H[Select best attempt]
	H --> I[Finalize as not shippable]
	F --> J[Lesson and audit log]
	I --> J
	J --> K[Persistent failure memory]
```

## Quality bar

The lesson ships only when every check passes. There is no partial-credit pass.

| Layer | Checks |
| --- | --- |
| LLM rubric | accurate and grounded, beginner language, example teaching, jargon explanation, definition, why it matters, workflow, logical flow |
| Deterministic rules | 500+ words, 5+ level-two headings, Summary, Quiz, What is phrase, Example phrase, 3+ quiz questions, answer key, average sentence length below 20 words, every planned section heading |

The `accurate_grounded` check judges whether the lesson is accurate and does not invent unsupported claims, based on the model's general knowledge. This is intentionally not live web search.

## Setup

The project targets Python 3.11 or newer. From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add a Gemini API key to `.env` for a real run:

```text
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.0-flash
```

The API key is never printed or committed.

## Run

Run with Gemini. The topic is arbitrary; `Introduction to RAG` is only an example:

```powershell
python app.py --topic "Introduction to RAG"
python app.py --topic "Introduction to Python"
```

The CLI writes:

- `outputs/lesson_run_XXX.md` - the passing lesson, or the best failed attempt when retries are exhausted (one unique file per run)
- `logs/run_XXX.json` - structured attempt and rejection history
- `memory/memory.json` - recurring failure counts and improvement lessons

If all three attempts fail, the process exits with a nonzero status and the log marks the result as `max_retries_reached`. The selected lesson is for diagnosis, not a passing submission.

## Project structure

```text
app.py                  Gemini-backed CLI
config.py               environment and path configuration
schemas.py              Pydantic planning and evaluation contracts
agents/                 planner, generator, evaluator, feedback
graph/                  LessonState and LangGraph workflow
utils/                  Gemini adapter, metrics, validator, I/O
memory/                 persistent recurring-failure store
prompts/                tunable prompt templates
docs/design.md          architecture and trade-offs
docs/loom_script.md     15-20 minute walkthrough outline
examples/               sanitized sample audit log
```
## Memory behavior

The store is keyed by stable check IDs rather than raw model feedback. A check is counted once per run even if it fails in multiple attempts. The next run receives at most three recurring lessons under a character cap, which prevents prompts from growing without limit.

## API call budget

The normal path uses one planner call, up to three generator calls, and up to three evaluator calls: seven calls maximum. Structured-output parsing has one bounded repair call per failed response. Feedback is deterministic and does not consume a model call.

## Design notes and limitations

See [docs/design.md](docs/design.md) for the design reasoning and trade-offs. The main limitations are heuristic sentence and quiz parsing, model variability, and the lack of a human approval node. The system is a take-home project, not a production content publishing service.

