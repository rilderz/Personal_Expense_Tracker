
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date, datetime

# ---------------- DATABASE ----------------

conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    expense_date TEXT NOT NULL
)
""")

conn.commit()

# ---------------- APPLICATION ----------------

root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("1050x650")
root.minsize(850, 550)
root.configure(bg="#f1f5f9")

# ---------------- COLORS ----------------

BG = "#f1f5f9"
DARK = "#172554"
BLUE = "#2563eb"
GREEN = "#15803d"
RED = "#dc2626"
WHITE = "#ffffff"
TEXT = "#1e293b"

categories = [
    "Food",
    "Transport",
    "Rent",
    "Shopping",
    "Education",
    "Entertainment",
    "Healthcare",
    "Utilities",
    "Other"
]

# ---------------- DATABASE FUNCTIONS ----------------

def add_expense():
    description = description_entry.get().strip()
    amount_text = amount_entry.get().strip()
    category = category_box.get()
    expense_date = date_entry.get().strip()

    if not description or not amount_text or not category or not expense_date:
        messagebox.showwarning("Missing Information",
                               "Please fill in all fields.")
        return

    try:
        amount = float(amount_text)

        if amount <= 0:
            raise ValueError

        datetime.strptime(expense_date, "%Y-%m-%d")

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Enter a valid positive amount and date (YYYY-MM-DD)."
        )
        return

    cursor.execute("""
        INSERT INTO expenses
        (description, amount, category, expense_date)
        VALUES (?, ?, ?, ?)
    """, (description, amount, category, expense_date))

    conn.commit()

    description_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    category_box.set("")
    date_entry.delete(0, tk.END)
    date_entry.insert(0, date.today().isoformat())

    refresh_data()
    messagebox.showinfo("Success", "Expense added successfully!")

def load_expenses():
    for item in expense_table.get_children():
        expense_table.delete(item)

    selected_category = filter_box.get()

    if selected_category == "All":
        cursor.execute("""
            SELECT * FROM expenses ORDER BY expense_date DESC, id DESC
        """)
    else:
        cursor.execute("""
            SELECT * FROM expenses
            WHERE category = ?
            ORDER BY expense_date DESC, id DESC
        """, (selected_category,))

    records = cursor.fetchall()

    for record in records:
        expense_table.insert("", tk.END, values=(
            record[0],
            record[1],
            f"KES {record[2]:,.2f}",
            record[3],
            record[4]
        ))

def delete_expense():
    selected = expense_table.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select an expense to delete."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm Deletion",
        "Are you sure you want to delete this expense?"
    )

    if confirm:
        item = expense_table.item(selected[0])
        expense_id = item["values"][0]

        cursor.execute(
            "DELETE FROM expenses WHERE id = ?",
            (expense_id,)
        )

        conn.commit()
        refresh_data()

def update_summary():
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM expenses")
    count = cursor.fetchone()[0]

    total_label.config(text=f"KES {total:,.2f}")
    count_label.config(text=str(count))

def show_category_summary():
    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """)

    records = cursor.fetchall()

    if not records:
        messagebox.showinfo("Summary", "No expenses recorded yet.")
        return

    report = "EXPENSES BY CATEGORY\n\n"

    for category, amount in records:
        report += f"{category}: KES {amount:,.2f}\n"

    messagebox.showinfo("Category Summary", report)

def refresh_data():
    load_expenses()
    update_summary()

def apply_filter(event=None):
    load_expenses()

def close_application():
    conn.close()
    root.destroy()

# ---------------- HEADER ----------------

header = tk.Frame(root, bg=DARK, height=85)
header.pack(fill="x")

tk.Label(
    header,
    text="PERSONAL EXPENSE TRACKER",
    font=("Arial", 22, "bold"),
    bg=DARK,
    fg=WHITE
).pack(pady=(15, 2))

tk.Label(
    header,
    text="Track your money. Understand your spending.",
    font=("Arial", 10),
    bg=DARK,
    fg="#bfdbfe"
).pack()

# ---------------- DASHBOARD ----------------

dashboard = tk.Frame(root, bg=BG)
dashboard.pack(fill="x", padx=20, pady=15)

total_card = tk.Frame(dashboard, bg=WHITE, padx=20, pady=12)
total_card.pack(side="left", fill="x", expand=True, padx=(0, 8))

tk.Label(
    total_card,
    text="TOTAL EXPENSES",
    font=("Arial", 10, "bold"),
    bg=WHITE,
    fg=TEXT
).pack(anchor="w")

total_label = tk.Label(
    total_card,
    text="KES 0.00",
    font=("Arial", 21, "bold"),
    bg=WHITE,
    fg=BLUE
)
total_label.pack(anchor="w", pady=5)

count_card = tk.Frame(dashboard, bg=WHITE, padx=20, pady=12)
count_card.pack(side="left", fill="x", expand=True, padx=(8, 0))

tk.Label(
    count_card,
    text="TRANSACTIONS",
    font=("Arial", 10, "bold"),
    bg=WHITE,
    fg=TEXT
).pack(anchor="w")

count_label = tk.Label(
    count_card,
    text="0",
    font=("Arial", 21, "bold"),
    bg=WHITE,
    fg=GREEN
)
count_label.pack(anchor="w", pady=5)

# ---------------- MAIN CONTENT ----------------

content = tk.Frame(root, bg=BG)
content.pack(fill="both", expand=True, padx=20, pady=5)

# ---------------- LEFT: ADD EXPENSE ----------------

form = tk.Frame(content, bg=WHITE, padx=18, pady=18)
form.pack(side="left", fill="y", padx=(0, 12))

tk.Label(
    form,
    text="Add New Expense",
    font=("Arial", 15, "bold"),
    bg=WHITE,
    fg=DARK
).pack(anchor="w", pady=(0, 15))

def create_field(label_text):
    tk.Label(
        form,
        text=label_text,
        font=("Arial", 10, "bold"),
        bg=WHITE,
        fg=TEXT
    ).pack(anchor="w", pady=(8, 4))

create_field("Description")
description_entry = tk.Entry(form, width=27, font=("Arial", 11))
description_entry.pack()

create_field("Amount (KES)")
amount_entry = tk.Entry(form, width=27, font=("Arial", 11))
amount_entry.pack()

create_field("Category")
category_box = ttk.Combobox(
    form,
    values=categories,
    state="readonly",
    width=24
)
category_box.pack()

create_field("Date (YYYY-MM-DD)")
date_entry = tk.Entry(form, width=27, font=("Arial", 11))
date_entry.pack()
date_entry.insert(0, date.today().isoformat())

tk.Button(
    form,
    text="ADD EXPENSE",
    command=add_expense,
    bg=BLUE,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=15,
    pady=10,
    cursor="hand2"
).pack(fill="x", pady=(20, 8))

tk.Button(
    form,
    text="DELETE SELECTED",
    command=delete_expense,
    bg=RED,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    relief="flat",
    pady=10,
    cursor="hand2"
).pack(fill="x", pady=5)

tk.Button(
    form,
    text="CATEGORY SUMMARY",
    command=show_category_summary,
    bg=GREEN,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    relief="flat",
    pady=10,
    cursor="hand2"
).pack(fill="x", pady=5)

# ---------------- RIGHT: EXPENSE TABLE ----------------

records_frame = tk.Frame(content, bg=WHITE, padx=15, pady=15)
records_frame.pack(side="left", fill="both", expand=True)

tk.Label(
    records_frame,
    text="Expense History",
    font=("Arial", 15, "bold"),
    bg=WHITE,
    fg=DARK
).pack(anchor="w", pady=(0, 12))

filter_frame = tk.Frame(records_frame, bg=WHITE)
filter_frame.pack(fill="x", pady=(0, 10))

tk.Label(
    filter_frame,
    text="Filter:",
    bg=WHITE,
    fg=TEXT,
    font=("Arial", 10)
).pack(side="left", padx=(0, 8))

filter_box = ttk.Combobox(
    filter_frame,
    values=["All"] + categories,
    state="readonly",
    width=18
)
filter_box.set("All")
filter_box.pack(side="left")
filter_box.bind("<<ComboboxSelected>>", apply_filter)

columns = ("ID", "Description", "Amount", "Category", "Date")

expense_table = ttk.Treeview(
    records_frame,
    columns=columns,
    show="headings",
    height=15
)

for col in columns:
    expense_table.heading(col, text=col)
    expense_table.column(col, anchor="center", width=100)

expense_table.column("ID", width=40)
expense_table.column("Description", width=130)

scrollbar = ttk.Scrollbar(
    records_frame,
    orient="vertical",
    command=expense_table.yview
)

expense_table.configure(yscrollcommand=scrollbar.set)

expense_table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# ---------------- FOOTER ----------------

footer = tk.Frame(root, bg=BG)
footer.pack(fill="x", padx=20, pady=10)

tk.Label(
    footer,
    text="Personal Expense Tracker | Python + SQLite",
    font=("Arial", 9),
    bg=BG,
    fg="#64748b"
).pack(side="left")

tk.Button(
    footer,
    text="Refresh",
    command=refresh_data,
    bg=DARK,
    fg=WHITE,
    relief="flat",
    padx=15,
    cursor="hand2"
).pack(side="right")

# ---------------- START APPLICATION ----------------

root.protocol("WM_DELETE_WINDOW", close_application)

refresh_data()

root.mainloop()