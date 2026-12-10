"""Question and Answer data models."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Question:
    topic: str
    qtype: str  # "open" | "closed"
    difficulty: int
    points: int
    question_text: str
    id: int | None = None
    created_at: str | None = None


@dataclass
class Answer:
    question_id: int | None
    answer_text: str
    is_correct: bool
    position: int
    id: int | None = None
