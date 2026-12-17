import tkinter as tk
from tkinter import messagebox, ttk

from src.quiz.service import QuizService
from src.result.service import ResultService
from src.student.service import StudentService


class ResultsForm(ttk.Frame):
    def __init__(
        self,
        parent,
        result_service: ResultService,
        student_service: StudentService,
        quiz_service: QuizService,
    ):
        super().__init__(parent)
        self.results = result_service
        self.students = student_service
        self.quizzes = quiz_service

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        ttk.Label(self, text="Results", style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )

        form = ttk.LabelFrame(self, text="Record result", padding=12)
        form.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        form.columnconfigure(1, weight=1)

        self.student_var = tk.StringVar()
        self.quiz_var = tk.StringVar()
        self.score_var = tk.StringVar()

        ttk.Label(form, text="Student").grid(row=0, column=0, sticky="w", pady=4)
        self.student_combo = ttk.Combobox(form, textvariable=self.student_var, state="readonly")
        self.student_combo.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Quiz").grid(row=1, column=0, sticky="w", pady=4)
        self.quiz_combo = ttk.Combobox(form, textvariable=self.quiz_var, state="readonly")
        self.quiz_combo.grid(row=1, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Score").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.score_var).grid(row=2, column=1, sticky="ew", pady=4)

        ttk.Button(form, text="Save result", command=self._on_record).grid(
            row=3, column=0, columnspan=2, sticky="e", pady=(16, 0)
        )

        right = ttk.LabelFrame(self, text="Browse results", padding=12)
        right.grid(row=1, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)

        filter_row = ttk.Frame(right)
        filter_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Button(filter_row, text="By selected quiz", command=self._list_by_quiz).pack(
            side="left"
        )
        ttk.Button(
            filter_row,
            text="By selected student",
            style="Secondary.TButton",
            command=self._list_by_student,
        ).pack(side="left", padx=6)

        cols = ("id", "student", "quiz", "score", "taken")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", selectmode="browse")
        for key, label, width in (
            ("id", "ID", 40),
            ("student", "Student", 140),
            ("quiz", "Quiz", 140),
            ("score", "Score", 60),
            ("taken", "Taken at", 130),
        ):
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, anchor="w")
        self.tree.grid(row=2, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        scroll.grid(row=2, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scroll.set)

        ttk.Button(
            right, text="Delete selected", style="Danger.TButton", command=self._delete_selected
        ).grid(row=3, column=0, sticky="e", pady=(10, 0))

        self.refresh()

    def refresh(self):
        students = self.students.list_all()
        self.student_combo["values"] = [
            f"{s.id}: {s.surname} {s.first_name} ({s.class_number}{s.class_letter})"
            for s in students
        ]
        quizzes = self.quizzes.list_all()
        self.quiz_combo["values"] = [
            f"{q.id}: {q.title} [{q.group_label or '-'}]" for q in quizzes
        ]

    def record_result(self, student_id, quiz_id, score):
        rid = self.results.add(student_id, quiz_id, score)
        self.list_by_quiz(quiz_id)
        return rid

    def list_by_quiz(self, quiz_id):
        self._show_results(self.results.list_by_quiz(quiz_id))

    def list_by_student(self, student_id):
        self._show_results(self.results.list_by_student(student_id))

    def _show_results(self, rows):
        student_map = {s.id: s for s in self.students.list_all()}
        quiz_map = {q.id: q for q in self.quizzes.list_all()}
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            student = student_map.get(r.student_id)
            quiz = quiz_map.get(r.quiz_id)
            student_label = (
                f"{student.surname} {student.first_name}" if student else str(r.student_id)
            )
            quiz_label = (
                f"{quiz.title} [{quiz.group_label or '-'}]" if quiz else str(r.quiz_id)
            )
            taken = (r.taken_at or "")[:19].replace("T", " ")
            self.tree.insert(
                "",
                "end",
                iid=str(r.id),
                values=(r.id, student_label, quiz_label, r.score, taken),
            )

    def _selected_student_id(self):
        value = self.student_var.get()
        if not value or ":" not in value:
            return None
        return int(value.split(":", 1)[0])

    def _selected_quiz_id(self):
        value = self.quiz_var.get()
        if not value or ":" not in value:
            return None
        return int(value.split(":", 1)[0])

    def _on_record(self):
        student_id = self._selected_student_id()
        quiz_id = self._selected_quiz_id()
        if student_id is None or quiz_id is None:
            messagebox.showwarning("Missing data", "Select a student and a quiz.")
            return
        try:
            score = int(self.score_var.get().strip())
        except ValueError:
            messagebox.showwarning("Invalid data", "Score must be an integer.")
            return
        try:
            self.record_result(student_id, quiz_id, score)
            self.score_var.set("")
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))

    def _list_by_quiz(self):
        quiz_id = self._selected_quiz_id()
        if quiz_id is None:
            messagebox.showinfo("Results", "Select a quiz in the form.")
            return
        self.list_by_quiz(quiz_id)

    def _list_by_student(self):
        student_id = self._selected_student_id()
        if student_id is None:
            messagebox.showinfo("Results", "Select a student in the form.")
            return
        self.list_by_student(student_id)

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        rid = int(sel[0])
        if not messagebox.askyesno("Delete", f"Delete result #{rid}?"):
            return
        self.results.delete(rid)
        self.tree.delete(sel[0])
