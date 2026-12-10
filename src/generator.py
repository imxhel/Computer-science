"""Quiz generation algorithms (unique sampling + A/B balance)."""

from __future__ import annotations

import random

from src.question.model import Question
from src.quiz.model import Quiz
from src.quiz.service import QuizService


class QuizGenerator:
    def __init__(self, quiz_service: QuizService) -> None:
        self.quiz_service = quiz_service

    def sample_unique(self, pool: list[Question], n: int) -> list[Question]:
        if n > len(pool):
            raise ValueError(f"Cannot sample {n} questions from a pool of {len(pool)}")
        return random.sample(pool, n)

    def generate_balanced_pair(
        self,
        pool: list[Question],
        n: int,
        tolerance: int = 1,
        max_attempts: int = 200,
    ) -> tuple[list[Question], list[Question]]:
        """Return two distinct n-question sets with similar total points."""
        if 2 * n > len(pool):
            raise ValueError(
                f"Need at least {2 * n} questions in the pool to build groups A and B"
            )

        best: tuple[list[Question], list[Question]] | None = None
        best_diff = float("inf")

        for _ in range(max_attempts):
            picked = self.sample_unique(pool, 2 * n)
            group_a = picked[:n]
            group_b = picked[n:]
            diff = abs(self._total_points(group_a) - self._total_points(group_b))
            if diff < best_diff:
                best = (group_a, group_b)
                best_diff = diff
            if diff <= tolerance:
                return group_a, group_b

        assert best is not None
        return best

    def save_quiz(
        self,
        title: str,
        group_label: str | None,
        questions: list[Question],
    ) -> int:
        return self.quiz_service.save(title, group_label, questions)

    def generate_and_save(
        self,
        pool: list[Question],
        n: int,
        title: str,
        tolerance: int = 1,
    ) -> tuple[Quiz, Quiz]:
        group_a, group_b = self.generate_balanced_pair(pool, n, tolerance)
        id_a = self.save_quiz(title, "A", group_a)
        id_b = self.save_quiz(title, "B", group_b)
        quiz_a = self.quiz_service.get(id_a)
        quiz_b = self.quiz_service.get(id_b)
        assert quiz_a is not None and quiz_b is not None
        return quiz_a, quiz_b

    @staticmethod
    def _total_points(questions: list[Question]) -> int:
        return sum(q.points for q in questions)
