"""Quiz and QuizItem data models."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Quiz:
    title: str
    group_label: str | None = None
    id: int | None = None
    created_at: str | None = None


@dataclass
class QuizItem:
    quiz_id: int
    question_id: int
    position: int
