import tkinter as tk
from tkinter import ttk

from src.gui import theme
from src.gui.question_form import QuestionForm
from src.gui.quiz_form import QuizForm
from src.gui.results_form import ResultsForm
from src.gui.students_form import StudentsForm


class MainWindow:
    def __init__(
        self,
        root,
        question_service,
        student_service,
        quiz_service,
        result_service,
        generator,
        exporter,
    ):
        self.root = root
        self.root.title("Quiz Sheet Generator")
        self.root.geometry("1100x680")
        self.root.minsize(900, 560)

        theme.apply_theme(root)
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        nav = tk.Frame(root, bg=theme.NAV, width=180)
        nav.grid(row=0, column=0, sticky="nsw")
        nav.grid_propagate(False)

        tk.Label(
            nav,
            text="Quiz Sheets",
            bg=theme.NAV,
            fg=theme.WHITE,
            font=theme.FONT_TITLE,
            anchor="w",
            padx=16,
            pady=20,
        ).pack(fill="x")

        self._nav_buttons = {}
        for key, label, command in (
            ("bank", "Question bank", self.show_bank_view),
            ("quiz", "Quizzes", self.show_quiz_view),
            ("students", "Students", self.show_students_view),
            ("results", "Results", self.show_results_view),
        ):
            btn = theme.nav_button(nav, label, command)
            btn.pack(fill="x")
            self._nav_buttons[key] = btn

        self.content = ttk.Frame(root, padding=20)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(0, weight=1)

        self.bank_view = QuestionForm(self.content, question_service)
        self.quiz_view = QuizForm(
            self.content, question_service, quiz_service, generator, exporter
        )
        self.students_view = StudentsForm(self.content, student_service)
        self.results_view = ResultsForm(
            self.content, result_service, student_service, quiz_service
        )
        self._views = {
            "bank": self.bank_view,
            "quiz": self.quiz_view,
            "students": self.students_view,
            "results": self.results_view,
        }
        self.show_bank_view()

    def show_bank_view(self):
        self._show("bank")
        self.bank_view.refresh_list()

    def show_quiz_view(self):
        self._show("quiz")
        self.quiz_view.refresh()

    def show_students_view(self):
        self._show("students")
        self.students_view.refresh_list()

    def show_results_view(self):
        self._show("results")
        self.results_view.refresh()

    def _show(self, key):
        for view in self._views.values():
            view.grid_forget()
        self._views[key].grid(row=0, column=0, sticky="nsew")
        theme.set_nav_active(self._nav_buttons, key)
