from src.database import Database
from src.student.model import Student


class StudentService:
    def __init__(self, db: Database):
        self.db = db

    def add(self, student: Student):
        cur = self.db.execute(
            """
            INSERT INTO student (first_name, surname, class_number, class_letter)
            VALUES (?, ?, ?, ?)
            """,
            (
                student.first_name,
                student.surname,
                student.class_number,
                student.class_letter,
            ),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def update(self, student_id, student: Student):
        self.db.execute(
            """
            UPDATE student
            SET first_name = ?, surname = ?, class_number = ?, class_letter = ?
            WHERE id = ?
            """,
            (
                student.first_name,
                student.surname,
                student.class_number,
                student.class_letter,
                student_id,
            ),
        )
        self.db.commit()

    def delete(self, student_id):
        self.db.execute("DELETE FROM student WHERE id = ?", (student_id,))
        self.db.commit()

    def list_all(self):
        rows = self.db.query("SELECT * FROM student ORDER BY surname, first_name")
        return [self._row_to_student(r) for r in rows]

    def list_by_class(self, class_number, class_letter):
        rows = self.db.query(
            """
            SELECT * FROM student
            WHERE class_number = ? AND class_letter = ?
            ORDER BY surname, first_name
            """,
            (class_number, class_letter),
        )
        return [self._row_to_student(r) for r in rows]

    def _row_to_student(self, row):
        return Student(
            id=row["id"],
            first_name=row["first_name"],
            surname=row["surname"],
            class_number=row["class_number"],
            class_letter=row["class_letter"],
        )
