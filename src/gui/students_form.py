import tkinter as tk
from tkinter import messagebox, ttk

from src.student.model import Student
from src.student.service import StudentService


class StudentsForm(ttk.Frame):
    def __init__(self, parent, student_service: StudentService):
        super().__init__(parent)
        self.service = student_service
        self._editing_id = None

        self.columnconfigure(0, weight=2)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        ttk.Label(self, text="Students", style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )

        left = ttk.Frame(self)
        left.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        filter_row = ttk.Frame(left)
        filter_row.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(filter_row, text="Class").pack(side="left")
        self.class_num_var = tk.StringVar()
        self.class_letter_var = tk.StringVar()
        ttk.Entry(filter_row, textvariable=self.class_num_var, width=4).pack(side="left", padx=4)
        ttk.Entry(filter_row, textvariable=self.class_letter_var, width=3).pack(side="left")
        ttk.Button(filter_row, text="Filter", command=self._apply_filter).pack(side="left", padx=6)
        ttk.Button(
            filter_row, text="All", style="Secondary.TButton", command=self.refresh_list
        ).pack(side="left")

        cols = ("id", "surname", "first", "class")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", selectmode="browse")
        for key, label, width in (
            ("id", "ID", 40),
            ("surname", "Surname", 120),
            ("first", "First name", 120),
            ("class", "Class", 70),
        ):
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

        form = ttk.LabelFrame(self, text="Student", padding=12)
        form.grid(row=1, column=1, sticky="nsew")
        form.columnconfigure(1, weight=1)

        self.first_var = tk.StringVar()
        self.surname_var = tk.StringVar()
        self.number_var = tk.StringVar()
        self.letter_var = tk.StringVar()
        for i, (label, var) in enumerate(
            (
                ("First name", self.first_var),
                ("Surname", self.surname_var),
                ("Class number", self.number_var),
                ("Class letter", self.letter_var),
            )
        ):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=4)
            ttk.Entry(form, textvariable=var).grid(row=i, column=1, sticky="ew", pady=4)

        ttk.Button(form, text="Save", command=self._save).grid(
            row=4, column=0, columnspan=2, sticky="e", pady=(16, 0)
        )
        self.refresh_list()

    def refresh_list(self):
        self._fill(self.service.list_all())

    def list_by_class(self, number, letter):
        students = self.service.list_by_class(number, letter)
        self._fill(students)
        return students

    def add_student(self, s):
        sid = self.service.add(s)
        self.refresh_list()
        return sid

    def edit_student(self, student_id, s):
        self.service.update(student_id, s)
        self.refresh_list()

    def delete_student(self, student_id):
        self.service.delete(student_id)
        self.refresh_list()

    def clear_form(self):
        self._editing_id = None
        self.first_var.set("")
        self.surname_var.set("")
        self.number_var.set("")
        self.letter_var.set("")
        self.tree.selection_remove(self.tree.selection())

    def _fill(self, students):
        self.tree.delete(*self.tree.get_children())
        for s in students:
            self.tree.insert(
                "",
                "end",
                iid=str(s.id),
                values=(s.id, s.surname, s.first_name, f"{s.class_number}{s.class_letter}"),
            )

    def _apply_filter(self):
        num_raw = self.class_num_var.get().strip()
        letter = self.class_letter_var.get().strip()
        if not num_raw or not letter:
            messagebox.showwarning("Filter", "Enter class number and letter.")
            return
        try:
            number = int(num_raw)
        except ValueError:
            messagebox.showwarning("Filter", "Class number must be an integer.")
            return
        self.list_by_class(number, letter)

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        sid = int(sel[0])
        student = next((s for s in self.service.list_all() if s.id == sid), None)
        if student is None:
            return
        self._editing_id = sid
        self.first_var.set(student.first_name)
        self.surname_var.set(student.surname)
        self.number_var.set(str(student.class_number))
        self.letter_var.set(student.class_letter)

    def _collect(self):
        first = self.first_var.get().strip()
        surname = self.surname_var.get().strip()
        letter = self.letter_var.get().strip()
        if not first or not surname or not letter:
            messagebox.showwarning("Missing data", "First name, surname and class letter required.")
            return None
        try:
            number = int(self.number_var.get().strip())
        except ValueError:
            messagebox.showwarning("Invalid data", "Class number must be an integer.")
            return None
        return Student(
            first_name=first,
            surname=surname,
            class_number=number,
            class_letter=letter,
        )

    def _save(self):
        student = self._collect()
        if student is None:
            return
        try:
            if self._editing_id is None:
                self.add_student(student)
            else:
                self.edit_student(self._editing_id, student)
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))
            return
        self.clear_form()

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            return
        sid = int(sel[0])
        if not messagebox.askyesno("Delete", f"Delete student #{sid}?"):
            return
        try:
            self.delete_student(sid)
            self.clear_form()
        except Exception as exc:
            messagebox.showerror("Delete failed", str(exc))
