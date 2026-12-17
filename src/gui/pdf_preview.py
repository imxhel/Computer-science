from pathlib import Path

import tkinter as tk
from tkinter import ttk

import pymupdf
from PIL import Image, ImageTk

from src.gui import theme


class PdfPreviewWindow(tk.Toplevel):
    def __init__(self, parent, pdf_path, title="PDF preview"):
        super().__init__(parent)
        self.title(title)
        self.geometry("720x860")
        self.configure(bg=theme.BG)
        self.doc = pymupdf.open(Path(pdf_path))
        self.page_index = 0
        self._photo = None

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        frame = ttk.Frame(self, padding=8)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(frame, bg=theme.SURFACE, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        yscroll = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll = ttk.Scrollbar(frame, orient="horizontal", command=self.canvas.xview)
        xscroll.grid(row=1, column=0, sticky="ew")
        self.canvas.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

        controls = ttk.Frame(self, padding=(8, 0, 8, 8))
        controls.grid(row=1, column=0, sticky="ew")
        ttk.Button(
            controls, text="Previous", style="Secondary.TButton", command=self._prev_page
        ).pack(side="left")
        self.page_label = ttk.Label(controls, text="")
        self.page_label.pack(side="left", padx=12)
        ttk.Button(
            controls, text="Next", style="Secondary.TButton", command=self._next_page
        ).pack(side="left")
        ttk.Button(controls, text="Close", command=self._close).pack(side="right")

        self.protocol("WM_DELETE_WINDOW", self._close)
        self._show_page()

    def _show_page(self):
        page = self.doc[self.page_index]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4), alpha=False)
        image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        self._photo = ImageTk.PhotoImage(image)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self._photo)
        self.canvas.configure(scrollregion=(0, 0, pix.width, pix.height))
        self.page_label.configure(text=f"Page {self.page_index + 1} / {self.doc.page_count}")

    def _prev_page(self):
        if self.page_index > 0:
            self.page_index -= 1
            self._show_page()

    def _next_page(self):
        if self.page_index + 1 < self.doc.page_count:
            self.page_index += 1
            self._show_page()

    def _close(self):
        self.doc.close()
        self.destroy()
