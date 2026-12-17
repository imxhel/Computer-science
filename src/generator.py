import random

from src.quiz.service import QuizService


class QuizGenerator:
    def __init__(self, quiz_service: QuizService):
        self.quiz_service = quiz_service

    def sample_unique(self, pool, n):
        if n > len(pool):
            raise ValueError(f"Cannot sample {n} questions from a pool of {len(pool)}")
        return random.sample(pool, n)

    def generate_balanced_pair(self, pool, n, tolerance=1, max_attempts=200):
        if 2 * n > len(pool):
            raise ValueError(
                f"Need at least {2 * n} questions in the pool to build groups A and B"
            )

        best = None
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
        return best

    def save_quiz(self, title, group_label, questions):
        return self.quiz_service.save(title, group_label, questions)

    def generate_and_save(self, pool, n, title, tolerance=1):
        group_a, group_b = self.generate_balanced_pair(pool, n, tolerance)
        id_a = self.save_quiz(title, "A", group_a)
        id_b = self.save_quiz(title, "B", group_b)
        return self.quiz_service.get(id_a), self.quiz_service.get(id_b)

    def _total_points(self, questions):
        return sum(q.points for q in questions)
