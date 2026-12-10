"""Quiz persistence service."""

from __future__ import annotations

from datetime import datetime, timezone

from src.database import Database
from src.question.model import Question
from src.quiz.model import Quiz, QuizItem


class QuizService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def save(self, title: str, group_label: str | None, questions: list[Question]) -> int:
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO quiz (title, group_label, created_at)
            VALUES (?, ?, ?)
            """,
            (title, group_label, now),
        )
        quiz_id = int(cur.lastrowid)

        for position, question in enumerate(questions, start=1):
            if question.id is None:
                raise ValueError("Question must have an id to be saved on a quiz")
            self.db.execute(
                """
                INSERT INTO quiz_item (quiz_id, question_id, position)
                VALUES (?, ?, ?)
                """,
                (quiz_id, question.id, position),
            )

        self.db.commit()
        return quiz_id

    def get(self, quiz_id: int) -> Quiz | None:
        rows = self.db.query("SELECT * FROM quiz WHERE id = ?", (quiz_id,))
        if not rows:
            return None
        return self._row_to_quiz(rows[0])

    def get_items(self, quiz_id: int) -> list[QuizItem]:
        rows = self.db.query(
            """
            SELECT * FROM quiz_item
            WHERE quiz_id = ?
            ORDER BY position
            """,
            (quiz_id,),
        )
        return [
            QuizItem(
                quiz_id=r["quiz_id"],
                question_id=r["question_id"],
                position=r["position"],
            )
            for r in rows
        ]

    def list_all(self) -> list[Quiz]:
        rows = self.db.query("SELECT * FROM quiz ORDER BY id DESC")
        return [self._row_to_quiz(r) for r in rows]

    def delete(self, quiz_id: int) -> None:
        self.db.execute("DELETE FROM quiz WHERE id = ?", (quiz_id,))
        self.db.commit()

    @staticmethod
    def _row_to_quiz(row) -> Quiz:
        return Quiz(
            id=row["id"],
            title=row["title"],
            group_label=row["group_label"],
            created_at=row["created_at"],
        )
