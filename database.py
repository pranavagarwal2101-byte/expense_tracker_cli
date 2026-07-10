"""
database.py
------------
Handles all SQLite database interactions for the expense tracker.
Keeping DB logic separate from CLI/business logic is a common
intermediate-level Python practice (separation of concerns).
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent / "expenses.db"


@contextmanager
def get_connection():
    """Context manager so we never forget to close a DB connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Create tables if they don't already exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                payment_method TEXT DEFAULT 'cash'
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY,
                monthly_limit REAL NOT NULL
            )
        """)


def add_expense(date, category, amount, description, payment_method):
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO expenses (date, category, amount, description, payment_method)
               VALUES (?, ?, ?, ?, ?)""",
            (date, category, amount, description, payment_method),
        )
        return cursor.lastrowid


def get_all_expenses():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM expenses ORDER BY date DESC").fetchall()
        return [dict(row) for row in rows]


def get_expense_by_id(expense_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        return dict(row) if row else None


def delete_expense(expense_id):
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount > 0  # True if a row was actually deleted


def update_expense(expense_id, **fields):
    """Update only the fields provided, e.g. update_expense(3, amount=250)."""
    if not fields:
        return False
    allowed = {"date", "category", "amount", "description", "payment_method"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return False

    set_clause = ", ".join(f"{col} = ?" for col in updates)
    values = list(updates.values()) + [expense_id]

    with get_connection() as conn:
        cursor = conn.execute(f"UPDATE expenses SET {set_clause} WHERE id = ?", values)
        return cursor.rowcount > 0


def set_budget(category, monthly_limit):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO budgets (category, monthly_limit) VALUES (?, ?)
               ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit""",
            (category, monthly_limit),
        )


def get_all_budgets():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM budgets").fetchall()
        return {row["category"]: row["monthly_limit"] for row in rows}
