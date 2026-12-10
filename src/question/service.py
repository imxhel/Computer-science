"""Question bank CRUD service."""

from __future__ import annotations

from datetime import datetime, timezone

from src.database import Database
from src.question.model import Answer, Question


class QuestionService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def add(self, question: Question, answers: list[Answer]) -> int:
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO question (topic, qtype, difficulty, points, question_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                question.topic,
                question.qtype,
                question.difficulty,
                question.points,
                question.question_text,
                question.created_at or now,
            ),
        )
        question_id = cur.lastrowid
        self._insert_answers(question_id, answers)
        self.db.commit()
        return int(question_id)

    def update(self, question_id: int, question: Question, answers: list[Answer]) -> None:
        self.db.execute(
            """
            UPDATE question
            SET topic = ?, qtype = ?, difficulty = ?, points = ?, question_text = ?
            WHERE id = ?
            """,
            (
                question.topic,
                question.qtype,
                question.difficulty,
                question.points,
                question.question_text,
                question_id,
            ),
        )
        self.db.execute("DELETE FROM answer WHERE question_id = ?", (question_id,))
        self._insert_answers(question_id, answers)
        self.db.commit()

    def delete(self, question_id: int) -> None:
        self.db.execute("DELETE FROM question WHERE id = ?", (question_id,))
        self.db.commit()

    def get(self, question_id: int) -> Question | None:
        row = self.db.query("SELECT * FROM question WHERE id = ?", (question_id,))
        if not row:
            return None
        return self._row_to_question(row[0])

    def get_answers(self, question_id: int) -> list[Answer]:
        rows = self.db.query(
            """
            SELECT * FROM answer
            WHERE question_id = ?
            ORDER BY position
            """,
            (question_id,),
        )
        return [self._row_to_answer(r) for r in rows]

    def filter(
        self,
        topic: str | None = None,
        difficulty: int | None = None,
    ) -> list[Question]:
        clauses: list[str] = []
        params: list = []
        if topic is not None:
            clauses.append("topic = ?")
            params.append(topic)
        if difficulty is not None:
            clauses.append("difficulty = ?")
            params.append(difficulty)

        sql = "SELECT * FROM question"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        sql += " ORDER BY id"

        return [self._row_to_question(r) for r in self.db.query(sql, params)]

    def _insert_answers(self, question_id: int, answers: list[Answer]) -> None:
        for answer in answers:
            self.db.execute(
                """
                INSERT INTO answer (question_id, answer_text, is_correct, position)
                VALUES (?, ?, ?, ?)
                """,
                (
                    question_id,
                    answer.answer_text,
                    1 if answer.is_correct else 0,
                    answer.position,
                ),
            )

    @staticmethod
    def _row_to_question(row) -> Question:
        return Question(
            id=row["id"],
            topic=row["topic"],
            qtype=row["qtype"],
            difficulty=row["difficulty"],
            points=row["points"],
            question_text=row["question_text"],
            created_at=row["created_at"],
        )

    @staticmethod
    def _row_to_answer(row) -> Answer:
        return Answer(
            id=row["id"],
            question_id=row["question_id"],
            answer_text=row["answer_text"],
            is_correct=bool(row["is_correct"]),
            position=row["position"],
        )
