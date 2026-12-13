from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

from .db import ExpenseRepository
from .export import export_csv
from .models import format_cents, parse_amount, parse_date

CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Health", "Other"]
ALL = "All"


class ExpenseApp(tk.Tk):
    def __init__(self, repo: ExpenseRepository) -> None:
        super().__init__()
        self.repo = repo
        self.title("Expense Tracker")
        self.geometry("760x500")
        self.minsize(640, 420)

        self.status_var = tk.StringVar()
        self._build_form()
        self._build_toolbar()
        self._build_table()
        ttk.Label(self, textvariable=self.status_var, anchor="w", padding=(10, 4)).pack(
            fill="x", side="bottom"
        )

        self.bind("<Return>", lambda _e: self.add_expense())
        self.refresh()

    # ---- layout -------------------------------------------------------------
    def _build_form(self) -> None:
        frm = ttk.LabelFrame(self, text="New expense", padding=10)
        frm.pack(fill="x", padx=10, pady=(10, 5))

        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.note_var = tk.StringVar()

        for col, text in enumerate(["Date", "Amount", "Category", "Note"]):
            ttk.Label(frm, text=text).grid(row=0, column=col, sticky="w", padx=4)

        ttk.Entry(frm, textvariable=self.date_var, width=12).grid(row=1, column=0, padx=4, sticky="ew")
        self.amount_entry = ttk.Entry(frm, textvariable=self.amount_var, width=10)
        self.amount_entry.grid(row=1, column=1, padx=4, sticky="ew")
        ttk.Combobox(
            frm, textvariable=self.category_var, values=CATEGORIES, state="readonly", width=12
        ).grid(row=1, column=2, padx=4, sticky="ew")
        ttk.Entry(frm, textvariable=self.note_var).grid(row=1, column=3, padx=4, sticky="ew")
        ttk.Button(frm, text="Add", command=self.add_expense).grid(row=1, column=4, padx=4)

        frm.columnconfigure(3, weight=1)
        self.amount_entry.focus_set()

    def _build_toolbar(self) -> None:
        bar = ttk.Frame(self, padding=(10, 0))
        bar.pack(fill="x")

        ttk.Label(bar, text="Filter:").pack(side="left")
        self.filter_var = tk.StringVar(value=ALL)
        combo = ttk.Combobox(
            bar, textvariable=self.filter_var, values=[ALL, *CATEGORIES], state="readonly", width=12
        )
        combo.pack(side="left", padx=6)
        combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Button(bar, text="Export CSV…", command=self.export).pack(side="right")
        ttk.Button(bar, text="Delete selected", command=self.delete_selected).pack(side="right", padx=6)

    def _build_table(self) -> None:
        wrap = ttk.Frame(self, padding=10)
        wrap.pack(fill="both", expand=True)

        cols = ("date", "category", "amount", "note")
        widths = {"date": 110, "category": 120, "amount": 100, "note": 300}
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings", selectmode="browse")
        for c in cols:
            self.tree.heading(c, text=c.capitalize())
            self.tree.column(
                c, width=widths[c], anchor="e" if c == "amount" else "w", stretch=(c == "note")
            )

        scroll = ttk.Scrollbar(wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.tree.bind("<Delete>", lambda _e: self.delete_selected())

    # ---- behaviour ----------------------------------------------------------
    def _active_filter(self) -> str | None:
        value = self.filter_var.get()
        return None if value == ALL else value

    def refresh(self) -> None:
        self.tree.delete(*self.tree.get_children())
        expenses = self.repo.fetch(self._active_filter())
        for e in expenses:
            self.tree.insert(
                "",
                "end",
                iid=str(e.id),
                values=(e.spent_on.isoformat(), e.category, format_cents(e.amount_cents), e.note),
            )
        total = sum(e.amount_cents for e in expenses)
        self.status_var.set(f"{len(expenses)} expense(s) · total {format_cents(total)}")

    def add_expense(self) -> None:
        try:
            spent_on = parse_date(self.date_var.get())
            cents = parse_amount(self.amount_var.get())
        except ValueError as exc:
            messagebox.showerror("Invalid input", str(exc), parent=self)
            return

        self.repo.add(spent_on, cents, self.category_var.get(), self.note_var.get().strip())
        self.amount_var.set("")
        self.note_var.set("")
        self.amount_entry.focus_set()
        self.refresh()

    def delete_selected(self) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        if messagebox.askyesno("Delete expense", "Delete the selected expense?", parent=self):
            self.repo.delete(int(selection[0]))
            self.refresh()

    def export(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="expenses.csv",
        )
        if not path:
            return
        count = export_csv(self.repo.fetch(self._active_filter()), path)
        messagebox.showinfo("Export complete", f"Wrote {count} row(s) to {path}", parent=self)