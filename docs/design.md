# Design Notes

## Goal

The system must decide whether a beginner lesson is good enough to ship. A single generation prompt cannot provide that decision boundary, so the implementation separates planning, generation, evaluation, retry feedback, and finalization.

## Why LangGraph

The workflow has explicit state and conditional routing:

```text
planner -> generator -> evaluator
                       |       |
                       |       +-- pass -> finalize
                       +---------- fail -> feedback -> generator
                                      after attempt 3 -> finalize best attempt
```

LangGraph makes the retry boundary visible and guarantees that the graph has a finite route. `MAX_RETRIES = 2` means the generator can run at most three times.

## Why a planner

The planner produces section titles and teaching objectives before content exists. The generator must use those titles as level-two headings. The deterministic validator then checks that every planned section survived generation. This creates a concrete contract between planning and generation rather than treating the planner as decoration.

## Why a hybrid evaluator

An LLM is useful for qualities such as beginner language, explanation of jargon, examples, and logical flow. It is less reliable for simple counts and structural requirements. Python checks handle word count, headings, phrases, questions, answer keys, sentence length, and planned-section coverage.

The final verdict is recomputed in Python:

```text
overall_pass = all(LLM checks pass) AND all(deterministic checks pass)
```

The model cannot override a failed hard check. The evaluator also receives `references/rag_facts.md`, which makes the grounding check auditable for this fixed topic.

## Retry and failure policy

Every attempt is recorded. Feedback is deterministic, predictable, and does not add another API call. It includes the stable check ID, the evaluator reason, an actionable change, and the instruction to preserve sections that already passed.

If no attempt passes, the system chooses the attempt with the highest number of passed checks. A tie is broken by the deterministic validator score. The output is marked `max_retries_reached`, and the CLI exits nonzero. This prevents a useful diagnostic artifact from being misrepresented as a passing lesson.

## Memory design

Memory is intentionally small. It stores a count and concise improvement lesson for each stable check ID. Failures are deduplicated within a run, sorted by recurrence, and capped to the top three lessons and a character limit before prompt injection. Malformed memory falls back to an empty store with a warning rather than blocking generation.

## Dependency injection

`build_graph` receives planner, generator, evaluator, and feedback services. This keeps the orchestration boundary explicit and makes future manual or integration validation possible without changing the graph itself.

## Trade-offs

- A small approved facts file is less flexible than web search, but it makes the grounding boundary reproducible for this application.
- Deterministic feedback is less expressive than an LLM feedback agent, but it is cheaper, predictable, and easy to validate.
- Strict AND evaluation may reject lessons that are useful but imperfect. That matches the assignment's no-partial-credit requirement.
- Heading and quiz checks are deliberately lightweight heuristics. A production system would use richer Markdown parsing and human review.
- LangGraph brings transitive LangChain core packages, but the application does not use LangChain chains or agents.

## Known limitations

The system does not perform live retrieval, web grounding, plagiarism review, multilingual generation, or human approval. The model can still make a plausible but unsupported claim, so the approved facts file and strict evaluator prompt are safeguards rather than a formal proof of correctness.
