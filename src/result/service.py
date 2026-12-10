"""Result recording service."""

from __future__ import annotations

from datetime import datetime, timezone

from src.database import Database
from src.result.model import Result


class ResultService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def add(self, student_id: int, quiz_id: int, score: int) -> int:
        now = datetime.now(timezone.utc).isoformat()
        cur = self.db.execute(
            """
            INSERT INTO result (student_id, quiz_id, score, taken_at)
            VALUES (?, ?, ?, ?)
            """,
            (student_id, quiz_id, score, now),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def list_by_quiz(self, quiz_id: int) -> list[Result]:
        rows = self.db.query(
            """
            SELECT * FROM result
            WHERE quiz_id = ?
            ORDER BY taken_at DESC
            """,
            (quiz_id,),
        )
        return [self._row_to_result(r) for r in rows]

    def list_by_student(self, student_id: int) -> list[Result]:
        rows = self.db.query(
            """
            SELECT * FROM result
            WHERE student_id = ?
            ORDER BY taken_at DESC
            """,
            (student_id,),
        )
        return [self._row_to_result(r) for r in rows]

    def delete(self, result_id: int) -> None:
        self.db.execute("DELETE FROM result WHERE id = ?", (result_id,))
        self.db.commit()

    @staticmethod
    def _row_to_result(row) -> Result:
        return Result(
            id=row["id"],
            student_id=row["student_id"],
            quiz_id=row["quiz_id"],
            score=row["score"],
            taken_at=row["taken_at"],
        )
