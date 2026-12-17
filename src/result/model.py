from dataclasses import dataclass


@dataclass
class Result:
    student_id: int
    quiz_id: int
    score: int
    id: int | None = None
    taken_at: str | None = None
