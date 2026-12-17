import tkinter as tk
from tkinter import messagebox, ttk

from src.gui import theme
from src.question.model import Answer, Question
from src.question.service import QuestionService


class QuestionForm(ttk.Frame):
    def __init__(self, parent, question_service: QuestionService):
        super().__init__(parent)
        self.service = question_service
        self._editing_id = None
        self._answer_vars = []

        self.columnconfigure(0, weight=2)
        self.columnconfigure(1, weight=3)
        self.rowconfigure(1, weight=1)

        ttk.Label(self, text="Question bank", style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )

        left = ttk.Frame(self)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        filter_row = ttk.Frame(left)
        filter_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(filter_row, text="Topic").pack(side="left")
        self.topic_filter = ttk.Combobox(filter_row, width=16, state="normal")
        self.topic_filter.pack(side="left", padx=6)
        ttk.Button(filter_row, text="Filter", command=self.refresh_list).pack(side="left")
        ttk.Button(
            filter_row, text="All", style="Secondary.TButton", command=self._clear_filter
        ).pack(side="left", padx=4)

        cols = ("id", "topic", "type", "diff", "pts", "text")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
        headings = {
            "id": ("ID", 40),
            "topic": ("Topic", 90),
            "type": ("Type", 60),
            "diff": ("Diff", 40),
            "pts": ("Pts", 40),
            "text": ("Question", 220),
        }
        for key, (label, width) in headings.items():
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, anchor="w")
        self.tree.grid(row=1, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scroll.set)

        btns = ttk.Frame(left)
        btns.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(btns, text="New", style="Secondary.TButton", command=self.clear_form).pack(
            side="left"
        )
        ttk.Button(btns, text="Delete", style="Danger.TButton", command=self._delete_selected).pack(
            side="left", padx=6
        )

        form = ttk.LabelFrame(self, text="Question", padding=12)
        form.grid(row=1, column=1, sticky="nsew")
        form.columnconfigure(1, weight=1)

        self.topic_var = tk.StringVar()
        self.qtype_var = tk.StringVar(value="closed")
        self.diff_var = tk.StringVar(value="2")
        self.points_var = tk.StringVar(value="1")
        self.model_answer_var = tk.StringVar()
        vcmd = (self.register(self._digits_only), "%P")

        ttk.Label(form, text="Topic").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.topic_var).grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Type").grid(row=1, column=0, sticky="w", pady=4)
        type_box = ttk.Combobox(
            form, textvariable=self.qtype_var, values=("open", "closed"), state="readonly"
        )
        type_box.grid(row=1, column=1, sticky="ew", pady=4)
        type_box.bind("<<ComboboxSelected>>", self._on_qtype_change)

        ttk.Label(form, text="Difficulty").grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.diff_var, validate="key", validatecommand=vcmd).grid(
            row=2, column=1, sticky="ew", pady=4
        )

        ttk.Label(form, text="Points").grid(row=3, column=0, sticky="w", pady=4)
        ttk.Entry(form, textvariable=self.points_var, validate="key", validatecommand=vcmd).grid(
            row=3, column=1, sticky="ew", pady=4
        )

        ttk.Label(form, text="Question text").grid(row=4, column=0, sticky="nw", pady=4)
        self.text_box = tk.Text(
            form,
            height=5,
            wrap="word",
            font=theme.FONT,
            bg=theme.WHITE,
            fg=theme.TEXT,
            relief="solid",
            bd=1,
            highlightthickness=0,
        )
        self.text_box.grid(row=4, column=1, sticky="ew", pady=4)

        self.answers_label = ttk.Label(form, text="Answers")
        self.answers_label.grid(row=5, column=0, columnspan=2, sticky="w", pady=(10, 4))

        self.closed_answers = ttk.Frame(form)
        self.closed_answers.columnconfigure(0, weight=1)
        for i in range(4):
            text_var = tk.StringVar()
            correct_var = tk.BooleanVar(value=False)
            self._answer_vars.append((text_var, correct_var))
            ttk.Entry(self.closed_answers, textvariable=text_var).grid(
                row=i, column=0, sticky="ew", pady=2
            )
            ttk.Checkbutton(self.closed_answers, text="correct", variable=correct_var).grid(
                row=i, column=1, padx=(8, 0)
            )

        self.open_answer = ttk.Frame(form)
        self.open_answer.columnconfigure(0, weight=1)
        ttk.Entry(self.open_answer, textvariable=self.model_answer_var).grid(
            row=0, column=0, sticky="ew", pady=2
        )

        self.save_btn = ttk.Button(form, text="Save", command=self._save)
        self._sync_answer_ui()
        self.refresh_list()

    def refresh_list(self):
        topic = self.topic_filter.get().strip() or None
        questions = self.service.filter(topic=topic)
        self.tree.delete(*self.tree.get_children())
        for q in questions:
            preview = q.question_text.replace("\n", " ")
            if len(preview) > 60:
                preview = preview[:57] + "..."
            self.tree.insert(
                "",
                "end",
                iid=str(q.id),
                values=(q.id, q.topic, q.qtype, q.difficulty, q.points, preview),
            )
        self.topic_filter["values"] = sorted({q.topic for q in self.service.filter()})

    def clear_form(self):
        self._editing_id = None
        self.topic_var.set("")
        self.qtype_var.set("closed")
        self.diff_var.set("2")
        self.points_var.set("1")
        self.text_box.delete("1.0", "end")
        self.model_answer_var.set("")
        for text_var, correct_var in self._answer_vars:
            text_var.set("")
            correct_var.set(False)
        self.tree.selection_remove(self.tree.selection())
        self._sync_answer_ui()

    def _digits_only(self, proposed):
        return proposed == "" or proposed.isdigit()

    def _on_qtype_change(self, _event=None):
        self._sync_answer_ui()

    def _sync_answer_ui(self):
        self.closed_answers.grid_remove()
        self.open_answer.grid_remove()
        if self.qtype_var.get() == "open":
            self.answers_label.configure(text="Model answer (optional)")
            self.open_answer.grid(row=6, column=0, columnspan=2, sticky="ew")
        else:
            self.answers_label.configure(text="Answers")
            self.closed_answers.grid(row=6, column=0, columnspan=2, sticky="ew")
        self.save_btn.grid(row=7, column=0, columnspan=2, sticky="e", pady=(12, 0))

    def add_question(self, q, answers):
        qid = self.service.add(q, answers)
        self.refresh_list()
        return qid

    def edit_question(self, question_id, q, answers):
        self.service.update(question_id, q, answers)
        self.refresh_list()

    def delete_question(self, question_id):
        self.service.delete(question_id)
        self.refresh_list()

    def _clear_filter(self):
        self.topic_filter.set("")
        self.refresh_list()

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        qid = int(sel[0])
        q = self.service.get(qid)
        if q is None:
            return
        self._editing_id = qid
        self.topic_var.set(q.topic)
        self.qtype_var.set(q.qtype)
        self.diff_var.set(str(q.difficulty))
        self.points_var.set(str(q.points))
        self.text_box.delete("1.0", "end")
        self.text_box.insert("1.0", q.question_text)

        answers = self.service.get_answers(qid)
        self.model_answer_var.set("")
        for text_var, correct_var in self._answer_vars:
            text_var.set("")
            correct_var.set(False)
        if q.qtype == "open":
            if answers:
                self.model_answer_var.set(answers[0].answer_text)
        else:
            for i, (text_var, correct_var) in enumerate(self._answer_vars):
                if i < len(answers):
                    text_var.set(answers[i].answer_text)
                    correct_var.set(answers[i].is_correct)
        self._sync_answer_ui()

    def _collect(self):
        topic = self.topic_var.get().strip()
        text = self.text_box.get("1.0", "end").strip()
        qtype = self.qtype_var.get()
        if not topic or not text:
            messagebox.showwarning("Missing data", "Topic and question text are required.")
            return None
        try:
            difficulty = int(self.diff_var.get())
            points = int(self.points_var.get())
        except ValueError:
            messagebox.showwarning("Invalid data", "Difficulty and points must be integers.")
            return None
        if points < 1:
            messagebox.showwarning("Invalid data", "Points must be a positive integer.")
            return None

        answers = []
        if qtype == "open":
            model = self.model_answer_var.get().strip()
            if model:
                answers.append(
                    Answer(question_id=None, answer_text=model, is_correct=True, position=1)
                )
        else:
            for i, (text_var, correct_var) in enumerate(self._answer_vars, start=1):
                answer_text = text_var.get().strip()
                if not answer_text:
                    continue
                answers.append(
                    Answer(
                        question_id=None,
                        answer_text=answer_text,
                        is_correct=correct_var.get(),
                        position=i,
                    )
                )
            if not answers:
                messagebox.showwarning("Missing data", "Closed questions need at least one answer.")
                return None
            if not any(a.is_correct for a in answers):
                messagebox.showwarning("Missing data", "Mark at least one answer as correct.")
                return None

        q = Question(
            topic=topic,
            qtype=qtype,
            difficulty=difficulty,
            points=points,
            question_text=text,
        )
        return q, answers

    def _save(self):
        collected = self._collect()
        if collected is None:
            return
        q, answers = collected
        try:
            if self._editing_id is None:
                self.add_question(q, answers)
            else:
                self.edit_question(self._editing_id, q, answers)
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))
            return
        self.clear_form()
        self.refresh_list()

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        qid = int(sel[0])
        if not messagebox.askyesno("Delete", f"Delete question #{qid}?"):
            return
        try:
            self.delete_question(qid)
            self.clear_form()
        except Exception as exc:
            messagebox.showerror("Delete failed", str(exc))
