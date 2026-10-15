"""
gui.py - Main User Interface Module (Member A)
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from database import ExpenseDatabase, ValidationError, DEFAULT_CATEGORIES
from analysis import generate_category_pie_chart, generate_daily_bar_chart, generate_budget_chart


class ExpenseApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Smart Expense & Budget Analyzer")
        self.root.geometry("1150x720")
        self.root.minsize(950, 650)

        self.db = ExpenseDatabase()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tab_expenses = ttk.Frame(self.notebook)
        self.tab_analytics = ttk.Frame(self.notebook)
        self.tab_budgets = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_expenses, text=" Expenses & Entry ")
        self.notebook.add(self.tab_analytics, text=" Analytics & Charts ")
        self.notebook.add(self.tab_budgets, text=" Budget Management ")

        self.setup_expenses_tab()
        self.setup_analytics_tab()
        self.setup_budgets_tab()

        self.refresh_table()

    # ------------------------------------------------------------------ #
    # TAB 1: EXPENSES & ENTRY LAYOUT
    # ------------------------------------------------------------------ #
    def setup_expenses_tab(self):
        # Left Frame: Entry Form
        form_frame = ttk.LabelFrame(self.tab_expenses, text=" Add New Expense ", padding=15)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(form_frame, text="Date (YYYY-MM-DD):").pack(anchor=tk.W, pady=(0, 2))
        self.date_var = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        ttk.Entry(form_frame, textvariable=self.date_var, width=25).pack(anchor=tk.W, pady=(0, 10))

        ttk.Label(form_frame, text="Category:").pack(anchor=tk.W, pady=(0, 2))
        self.cat_var = tk.StringVar()
        self.cat_combobox = ttk.Combobox(form_frame, textvariable=self.cat_var, values=DEFAULT_CATEGORIES, width=22)
        self.cat_combobox.pack(anchor=tk.W, pady=(0, 10))
        self.cat_combobox.current(0)

        ttk.Label(form_frame, text="Amount (₹):").pack(anchor=tk.W, pady=(0, 2))
        self.amount_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.amount_var, width=25).pack(anchor=tk.W, pady=(0, 10))

        ttk.Label(form_frame, text="Description:").pack(anchor=tk.W, pady=(0, 2))
        self.desc_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.desc_var, width=25).pack(anchor=tk.W, pady=(0, 15))

        ttk.Button(form_frame, text="➕ Add Expense", command=self.on_add_expense).pack(fill=tk.X, pady=4)
        ttk.Button(form_frame, text="✏️ Edit Selected", command=self.on_edit_expense).pack(fill=tk.X, pady=4)
        ttk.Button(form_frame, text="🗑️ Delete Selected", command=self.on_delete_expense).pack(fill=tk.X, pady=4)

        ttk.Separator(form_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        ttk.Button(form_frame, text="📤 Export to CSV", command=self.on_export_csv).pack(fill=tk.X, pady=4)
        ttk.Button(form_frame, text="📥 Import from CSV", command=self.on_import_csv).pack(fill=tk.X, pady=4)

        # Right Frame: Search & Table
        table_frame = ttk.Frame(self.tab_expenses, padding=10)
        table_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Search Bar
        search_frame = ttk.Frame(table_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(search_frame, text="🔍 Search", command=self.on_search).pack(side=tk.LEFT, padx=2)
        ttk.Button(search_frame, text="❌ Clear", command=self.refresh_table).pack(side=tk.LEFT, padx=2)

        columns = ("id", "date", "category", "amount", "description")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended")
        
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Date")
        self.tree.heading("category", text="Category")
        self.tree.heading("amount", text="Amount (₹)")
        self.tree.heading("description", text="Description")

        self.tree.column("id", width=40, anchor=tk.CENTER)
        self.tree.column("date", width=100, anchor=tk.CENTER)
        self.tree.column("category", width=120, anchor=tk.W)
        self.tree.column("amount", width=100, anchor=tk.E)
        self.tree.column("description", width=220, anchor=tk.W)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # ------------------------------------------------------------------ #
    # TAB 2: ANALYTICS & CHARTS
    # ------------------------------------------------------------------ #
    def setup_analytics_tab(self):
        top_frame = ttk.Frame(self.tab_analytics, padding=10)
        top_frame.pack(fill=tk.X)
        ttk.Button(top_frame, text="🔄 Refresh Charts", command=self.refresh_charts).pack(side=tk.LEFT, padx=5)

        self.charts_frame = ttk.Frame(self.tab_analytics, padding=10)
        self.charts_frame.pack(fill=tk.BOTH, expand=True)

        self.pie_frame = ttk.Frame(self.charts_frame)
        self.pie_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.bar_frame = ttk.Frame(self.charts_frame)
        self.bar_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------ #
    # TAB 3: BUDGET MANAGEMENT
    # ------------------------------------------------------------------ #
    def setup_budgets_tab(self):
        left_frame = ttk.LabelFrame(self.tab_budgets, text=" Set Category Budget ", padding=15)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(left_frame, text="Category:").pack(anchor=tk.W, pady=(0, 2))
        self.budget_cat_var = tk.StringVar()
        ttk.Combobox(left_frame, textvariable=self.budget_cat_var, values=DEFAULT_CATEGORIES, width=22).pack(anchor=tk.W, pady=(0, 10))

        ttk.Label(left_frame, text="Monthly Limit (₹):").pack(anchor=tk.W, pady=(0, 2))
        self.budget_limit_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.budget_limit_var, width=25).pack(anchor=tk.W, pady=(0, 15))

        ttk.Button(left_frame, text="💾 Save Budget", command=self.on_save_budget).pack(fill=tk.X, pady=5)

        self.budget_chart_frame = ttk.Frame(self.tab_budgets, padding=10)
        self.budget_chart_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------ #
    # EVENT HANDLERS
    # ------------------------------------------------------------------ #
    def refresh_table(self, rows=None):
        self.tree.delete(*self.tree.get_children())
        data = rows if rows is not None else self.db.get_all_expenses()
        for row in data:
            self.tree.insert("", "end", iid=row["id"], values=(
                row["id"], row["date"], row["category"], f"{row['amount']:.2f}", row["description"]
            ))
        self.refresh_charts()

    def refresh_charts(self):
        for w in self.pie_frame.winfo_children(): w.destroy()
        for w in self.bar_frame.winfo_children(): w.destroy()
        for w in self.budget_chart_frame.winfo_children(): w.destroy()

        pie_canvas = FigureCanvasTkAgg(generate_category_pie_chart(self.db), master=self.pie_frame)
        pie_canvas.draw()
        pie_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        bar_canvas = FigureCanvasTkAgg(generate_daily_bar_chart(self.db), master=self.bar_frame)
        bar_canvas.draw()
        bar_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        budget_canvas = FigureCanvasTkAgg(generate_budget_chart(self.db), master=self.budget_chart_frame)
        budget_canvas.draw()
        budget_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def on_add_expense(self):
        try:
            self.db.add_expense(
                date=self.date_var.get(), category=self.cat_var.get(),
                amount=self.amount_var.get(), description=self.desc_var.get()
            )
            self.amount_var.set("")
            self.desc_var.set("")
            self.refresh_table()
            messagebox.showinfo("Success", "Expense added successfully!")
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def on_edit_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an expense to edit.")
            return

        item_id = int(selected[0])
        expense = self.db.get_expense(item_id)

        edit_win = tk.Toplevel(self.root)
        edit_win.title("Edit Expense")
        edit_win.geometry("300x250")

        ttk.Label(edit_win, text="Date:").pack(anchor=tk.W, padx=10, pady=2)
        e_date = ttk.Entry(edit_win)
        e_date.insert(0, expense["date"])
        e_date.pack(fill=tk.X, padx=10)

        ttk.Label(edit_win, text="Category:").pack(anchor=tk.W, padx=10, pady=2)
        e_cat = ttk.Combobox(edit_win, values=DEFAULT_CATEGORIES)
        e_cat.set(expense["category"])
        e_cat.pack(fill=tk.X, padx=10)

        ttk.Label(edit_win, text="Amount:").pack(anchor=tk.W, padx=10, pady=2)
        e_amount = ttk.Entry(edit_win)
        e_amount.insert(0, str(expense["amount"]))
        e_amount.pack(fill=tk.X, padx=10)

        ttk.Label(edit_win, text="Description:").pack(anchor=tk.W, padx=10, pady=2)
        e_desc = ttk.Entry(edit_win)
        e_desc.insert(0, expense["description"])
        e_desc.pack(fill=tk.X, padx=10)

        def save_edits():
            try:
                self.db.update_expense(
                    item_id, date=e_date.get(), category=e_cat.get(),
                    amount=e_amount.get(), description=e_desc.get()
                )
                edit_win.destroy()
                self.refresh_table()
                messagebox.showinfo("Success", "Expense updated successfully!")
            except ValidationError as err:
                messagebox.showerror("Validation Error", str(err))

        ttk.Button(edit_win, text="Save Changes", command=save_edits).pack(pady=15)

    def on_delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select at least one expense to delete.")
            return
        ids = [int(i) for i in selected]
        if messagebox.askyesno("Confirm Delete", f"Delete {len(ids)} selected item(s)?"):
            self.db.delete_many(ids)
            self.refresh_table()

    def on_search(self):
        query = self.search_var.get().strip()
        if query:
            results = self.db.search_expenses(keyword=query)
            self.refresh_table(rows=results)

    def on_export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if path:
            count = self.db.export_to_csv(path)
            messagebox.showinfo("Success", f"Exported {count} records to {path}")

    def on_import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if path:
            try:
                count = self.db.import_from_csv(path)
                self.refresh_table()
                messagebox.showinfo("Success", f"Imported {count} records from {path}")
            except ValidationError as err:
                messagebox.showerror("Import Error", str(err))

    def on_save_budget(self):
        cat = self.budget_cat_var.get()
        limit = self.budget_limit_var.get()
        try:
            self.db.set_budget(cat, limit)
            self.refresh_charts()
            messagebox.showinfo("Success", f"Budget limit for '{cat}' set to ₹{limit}")
        except ValidationError as err:
            messagebox.showerror("Validation Error", str(err))

    def on_closing(self):
        self.db.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseApp(root)
    root.mainloop()