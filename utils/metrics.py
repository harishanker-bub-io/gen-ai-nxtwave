from __future__ import annotations

import re


WORD_PATTERN = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z]+)?")
H2_PATTERN = re.compile(r"^\s*##\s+([^#].*?)\s*$", re.MULTILINE)


def word_count(text: str) -> int:
    return len(WORD_PATTERN.findall(text))


def extract_h2_headings(text: str) -> list[str]:
    return [heading.strip() for heading in H2_PATTERN.findall(text)]


def normalize_heading(heading: str) -> str:
    normalized = re.sub(r"^\s*\d+[.)\-:]?\s*", "", heading)
    normalized = re.sub(r"[^A-Za-z0-9\s]", " ", normalized)
    return " ".join(normalized.lower().split())


def sentence_word_counts(text: str) -> list[int]:
    without_headings = re.sub(r"^\s*#{1,6}\s+.*$", "", text, flags=re.MULTILINE)
    sentences = re.split(r"(?<=[.!?])\s+|\n{2,}", without_headings)
    return [word_count(sentence) for sentence in sentences if word_count(sentence)]


def average_sentence_length(text: str) -> float:
    counts = sentence_word_counts(text)
    if not counts:
        return 0.0
    return sum(counts) / len(counts)


def contains_phrase(text: str, phrase: str) -> bool:
    return re.search(re.escape(phrase), text, flags=re.IGNORECASE) is not None


def extract_quiz_section(text: str) -> str:
    matches = list(H2_PATTERN.finditer(text))
    quiz_start = None
    for match in matches:
        if "quiz" in normalize_heading(match.group(1)):
            quiz_start = match.end()
            break
    if quiz_start is None:
        return ""

    next_heading = next(
        (match.start() for match in matches if match.start() > quiz_start),
        len(text),
    )
    return text[quiz_start:next_heading]


QUESTION_MARKER_PATTERN = re.compile(
    r"^\s*(?:#{1,6}\s+)?(?:\*\*)?Question\s+\d+\b(?:\s*[):.]\s*(?:\*\*)?\s*\S+)?",
    re.IGNORECASE,
)
TRUE_FALSE_PATTERN = re.compile(
    r"\btrue\s*/\s*false\b|\btrue\s+or\s+false\b",
    re.IGNORECASE,
)
NUMBERED_QUESTION_PATTERN = re.compile(
    r"^\s*(?:[-*]\s+|\d+[).]\s+)[^\n?]+\?\s*$",
    re.MULTILINE,
)


def count_quiz_questions(text: str) -> int:
    quiz = extract_quiz_section(text)
    answer_key_match = re.search(
        r"^\s*#{2,6}\s*answer\s+key\b", quiz, re.IGNORECASE | re.MULTILINE
    )
    if answer_key_match:
        quiz = quiz[: answer_key_match.start()]

    count = 0
    for line in quiz.splitlines():
        if QUESTION_MARKER_PATTERN.search(line):
            count += 1
        elif TRUE_FALSE_PATTERN.search(line):
            count += 1
        elif NUMBERED_QUESTION_PATTERN.search(line):
            count += 1
    return count


def has_answer_key(text: str) -> bool:
    return re.search(
        r"^\s*(?:#{2,6}\s*)?(?:answer\s+key|answers)\b",
        extract_quiz_section(text),
        flags=re.IGNORECASE | re.MULTILINE,
    ) is not None
