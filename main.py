import tkinter as tk

from src.database import Database
from src.exporter import Exporter
from src.generator import QuizGenerator
from src.gui.main_window import MainWindow
from src.question.service import QuestionService
from src.quiz.service import QuizService
from src.result.service import ResultService
from src.student.service import StudentService


def main():
    db = Database()
    quizzes = QuizService(db)
    root = tk.Tk()
    MainWindow(
        root,
        QuestionService(db),
        StudentService(db),
        quizzes,
        ResultService(db),
        QuizGenerator(quizzes),
        Exporter(),
    )
    root.mainloop()


if __name__ == "__main__":
    main()
