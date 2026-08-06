# Approved facts: Introduction to RAG

This small reference set is the grounding boundary for this application. It is not a live web search system.

## Meaning

- RAG means Retrieval-Augmented Generation.
- Retrieval means finding useful information from a collection of documents or other stored data.
- Augmentation means adding the retrieved information to a user's question as context.
- Generation means producing a natural-language answer with a language model.

## Basic workflow

1. A user asks a question.
2. The system searches a knowledge collection for relevant passages.
3. The system places the passages beside the question in a prompt.
4. A language model uses the question and passages to write an answer.

## Why it matters

- A language model may not know private company information or information added after its training.
- RAG can provide relevant source material at answer time.
- Retrieved context can help an answer stay closer to the available documents.
- RAG does not guarantee truth. Poor documents or poor retrieval can still lead to a poor answer.

## Important distinctions

- A language model generates text; it is not automatically a database of every document.
- Retrieval is the search step. Generation is the answer-writing step.
- RAG is different from retraining a model. RAG supplies context without changing the model's internal weights.
- A simple RAG system can use documents, chunks of text, a search method, a prompt, and a language model.
