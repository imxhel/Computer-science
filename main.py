"""Entry point: open the local SQLite database (GUI comes later)."""

from __future__ import annotations

from src.database import Database
from src.question.service import QuestionService
from src.quiz.service import QuizService
from src.result.service import ResultService
from src.student.service import StudentService


def main() -> None:
    db = Database()
    questions = QuestionService(db)
    students = StudentService(db)
    quizzes = QuizService(db)
    results = ResultService(db)

    print(f"Database ready: {db.path}")
    print(f"Questions: {len(questions.filter())}")
    print(f"Students:  {len(students.list_all())}")
    print(f"Quizzes:   {len(quizzes.list_all())}")
    _ = results  # wired for later GUI screens


if __name__ == "__main__":
    main()
