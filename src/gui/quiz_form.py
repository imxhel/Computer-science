from pathlib import Path

import tkinter as tk
from tkinter import messagebox, ttk

from src.exporter import Exporter
from src.generator import QuizGenerator
from src.gui.pdf_preview import PdfPreviewWindow
from src.question.service import QuestionService
from src.quiz.service import QuizService

EXPORTS_DIR = Path(__file__).resolve().parent.parent.parent / "exports"


class QuizForm(ttk.Frame):
    def __init__(
        self,
        parent,
        question_service: QuestionService,
        quiz_service: QuizService,
        generator: QuizGenerator,
        exporter: Exporter,
    ):
        super().__init__(parent)
        self.questions = question_service
        self.quizzes = quiz_service
        self.generator = generator
        self.exporter = exporter

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        ttk.Label(self, text="Quizzes", style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )

        form = ttk.LabelFrame(self, text="Options", padding=12)
        form.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        form.columnconfigure(1, weight=1)

        self.topic_var = tk.StringVar()
        self.n_var = tk.StringVar(value="5")
        self.tol_var = tk.StringVar(value="1")
        self.title_var = tk.StringVar()

        fields = [
            (0, "Topic", self.topic_var, "topic"),
            (1, "Questions per group", self.n_var, None),
            (2, "Point tolerance", self.tol_var, None),
            (3, "Title", self.title_var, None),
        ]
        self.topic_combo = None
        for row, label, var, kind in fields:
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", pady=4)
            if kind == "topic":
                self.topic_combo = ttk.Combobox(form, textvariable=var)
                self.topic_combo.grid(row=row, column=1, sticky="ew", pady=4)
            else:
                ttk.Entry(form, textvariable=var).grid(row=row, column=1, sticky="ew", pady=4)

        ttk.Button(form, text="Generate A / B", command=self._on_generate).grid(
            row=4, column=0, columnspan=2, sticky="e", pady=(16, 0)
        )
        self.status = ttk.Label(form, text="", style="Muted.TLabel")
        self.status.grid(row=5, column=0, columnspan=2, sticky="w", pady=(12, 0))

        right = ttk.LabelFrame(self, text="Saved quizzes", padding=12)
        right.grid(row=1, column=1, sticky="nsew")
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)

        cols = ("id", "title", "group", "created")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", selectmode="browse")
        for key, label, width in (
            ("id", "ID", 40),
            ("title", "Title", 160),
            ("group", "Group", 60),
            ("created", "Created", 140),
        ):
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scroll.set)

        btns = ttk.Frame(right)
        btns.grid(row=1, column=0, sticky="e", pady=(10, 0))
        ttk.Button(
            btns, text="Preview PDF", style="Secondary.TButton", command=self._on_preview
        ).pack(side="left")
        ttk.Button(btns, text="Export PDF", command=self._on_export).pack(side="left", padx=6)

        self.refresh()

    def refresh(self):
        topics = sorted({q.topic for q in self.questions.filter()})
        if self.topic_combo is not None:
            self.topic_combo["values"] = topics
        self.tree.delete(*self.tree.get_children())
        for quiz in self.quizzes.list_all():
            created = (quiz.created_at or "")[:19].replace("T", " ")
            self.tree.insert(
                "",
                "end",
                iid=str(quiz.id),
                values=(quiz.id, quiz.title, quiz.group_label or "-", created),
            )

    def generate(self, topic, n, tolerance, title):
        pool = self.questions.filter(topic=topic)
        quiz_a, quiz_b = self.generator.generate_and_save(pool, n, title, tolerance)
        self.status.configure(text=f"Created quiz #{quiz_a.id} (A) and #{quiz_b.id} (B).")
        self.refresh()

    def _load_quiz_content(self, quiz_id):
        quiz = self.quizzes.get(quiz_id)
        if quiz is None:
            raise ValueError(f"Quiz {quiz_id} not found")
        questions = []
        answers_by_qid = {}
        for item in self.quizzes.get_items(quiz_id):
            q = self.questions.get(item.question_id)
            if q is None:
                continue
            questions.append(q)
            if q.id is not None:
                answers_by_qid[q.id] = self.questions.get_answers(q.id)
        return quiz, questions, answers_by_qid

    def _safe_stem(self, quiz):
        safe_title = "".join(c if c.isalnum() or c in "-_" else "_" for c in quiz.title)
        group = quiz.group_label or "X"
        return f"{safe_title}_group_{group}"

    def export_quiz(self, quiz_id):
        quiz, questions, answers_by_qid = self._load_quiz_content(quiz_id)
        stem = self._safe_stem(quiz)
        sheet = EXPORTS_DIR / f"{stem}.pdf"
        key = EXPORTS_DIR / f"{stem}_key.pdf"
        self.exporter.export_quiz_pdf(quiz, questions, answers_by_qid, sheet)
        self.exporter.export_answer_key_pdf(quiz, questions, answers_by_qid, key)
        return sheet

    def preview_quiz(self, quiz_id):
        quiz, questions, answers_by_qid = self._load_quiz_content(quiz_id)
        path = EXPORTS_DIR / f"preview_{self._safe_stem(quiz)}.pdf"
        self.exporter.export_quiz_pdf(quiz, questions, answers_by_qid, path)
        PdfPreviewWindow(
            self.winfo_toplevel(),
            path,
            title=f"Preview - {quiz.title} [{quiz.group_label or '-'}]",
        )
        return path

    def _selected_quiz_id(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return int(sel[0])

    def _on_generate(self):
        topic = self.topic_var.get().strip()
        title = self.title_var.get().strip()
        if not topic or not title:
            messagebox.showwarning("Missing data", "Topic and title are required.")
            return
        try:
            n = int(self.n_var.get())
            tolerance = int(self.tol_var.get())
        except ValueError:
            messagebox.showwarning("Invalid data", "N and tolerance must be integers.")
            return
        try:
            self.generate(topic, n, tolerance, title)
        except Exception as exc:
            messagebox.showerror("Generate failed", str(exc))

    def _on_preview(self):
        quiz_id = self._selected_quiz_id()
        if quiz_id is None:
            messagebox.showinfo("Preview", "Select a quiz first.")
            return
        try:
            self.preview_quiz(quiz_id)
        except Exception as exc:
            messagebox.showerror("Preview failed", str(exc))

    def _on_export(self):
        quiz_id = self._selected_quiz_id()
        if quiz_id is None:
            messagebox.showinfo("Export", "Select a quiz first.")
            return
        try:
            path = self.export_quiz(quiz_id)
            messagebox.showinfo(
                "Export",
                f"Saved sheet and answer key as PDF:\n{path}\n{path.with_name(path.stem + '_key.pdf')}",
            )
        except Exception as exc:
            messagebox.showerror("Export failed", str(exc))
