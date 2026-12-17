import tkinter as tk
from tkinter import ttk

BG = "#E6EBEF"
SURFACE = "#F4F6F8"
NAV = "#3A4A5A"
NAV_ACTIVE = "#4F6478"
ACCENT = "#5A7A94"
ACCENT_HOVER = "#4A6A84"
BORDER = "#9AA8B5"
TEXT = "#24303A"
MUTED = "#5C6B78"
DANGER = "#8B4A4A"
WHITE = "#FFFFFF"

FONT = ("Candara", 10)
FONT_BOLD = ("Candara", 10, "bold")
FONT_TITLE = ("Candara", 14, "bold")
FONT_NAV = ("Candara", 11)


def apply_theme(root: tk.Tk):
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=BG, foreground=TEXT, font=FONT, borderwidth=1)
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=TEXT, font=FONT)
    style.configure("Title.TLabel", background=BG, foreground=TEXT, font=FONT_TITLE)
    style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=FONT)

    style.configure(
        "TButton",
        background=ACCENT,
        foreground=WHITE,
        font=FONT_BOLD,
        borderwidth=0,
        focusthickness=0,
        padding=(12, 6),
    )
    style.map(
        "TButton",
        background=[("active", ACCENT_HOVER), ("disabled", BORDER)],
        foreground=[("disabled", MUTED)],
    )

    style.configure(
        "Secondary.TButton",
        background=NAV,
        foreground=WHITE,
        font=FONT,
        borderwidth=0,
        padding=(10, 5),
    )
    style.map("Secondary.TButton", background=[("active", NAV_ACTIVE)])

    style.configure(
        "Danger.TButton",
        background=DANGER,
        foreground=WHITE,
        font=FONT,
        borderwidth=0,
        padding=(10, 5),
    )
    style.map("Danger.TButton", background=[("active", "#733C3C")])

    style.configure(
        "TEntry",
        fieldbackground=WHITE,
        foreground=TEXT,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        padding=4,
    )
    style.configure(
        "TCombobox",
        fieldbackground=WHITE,
        foreground=TEXT,
        bordercolor=BORDER,
        arrowsize=14,
        padding=3,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", WHITE)],
        selectbackground=[("readonly", ACCENT)],
        selectforeground=[("readonly", WHITE)],
    )

    style.configure(
        "Treeview",
        background=WHITE,
        fieldbackground=WHITE,
        foreground=TEXT,
        bordercolor=BORDER,
        rowheight=26,
        font=FONT,
    )
    style.configure(
        "Treeview.Heading",
        background=NAV,
        foreground=WHITE,
        font=FONT_BOLD,
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", ACCENT)],
        foreground=[("selected", WHITE)],
    )
    style.map("Treeview.Heading", background=[("active", NAV_ACTIVE)])

    style.configure(
        "TLabelframe",
        background=BG,
        foreground=TEXT,
        bordercolor=BORDER,
        relief="solid",
    )
    style.configure("TLabelframe.Label", background=BG, foreground=TEXT, font=FONT_BOLD)

    style.configure(
        "Horizontal.TScrollbar",
        background=BORDER,
        troughcolor=SURFACE,
        bordercolor=BORDER,
        arrowsize=12,
    )
    style.configure(
        "Vertical.TScrollbar",
        background=BORDER,
        troughcolor=SURFACE,
        bordercolor=BORDER,
        arrowsize=12,
    )

    return style


def nav_button(parent, text, command):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=FONT_NAV,
        bg=NAV,
        fg=WHITE,
        activebackground=NAV_ACTIVE,
        activeforeground=WHITE,
        relief="flat",
        bd=0,
        highlightthickness=0,
        anchor="w",
        padx=16,
        pady=12,
        cursor="hand2",
    )


def set_nav_active(buttons, active_key):
    for key, btn in buttons.items():
        if key == active_key:
            btn.configure(bg=ACCENT, activebackground=ACCENT_HOVER)
        else:
            btn.configure(bg=NAV, activebackground=NAV_ACTIVE)
