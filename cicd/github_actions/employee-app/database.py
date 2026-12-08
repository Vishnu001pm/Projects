import sqlite3
import settings


def get_connection():
    conn = sqlite3.connect(settings.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                department TEXT NOT NULL
            )
        """)


def get_all_employees():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM employees ORDER BY id DESC"
        ).fetchall()


def add_employee(name, email, department):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO employees (name, email, department)
            VALUES (?, ?, ?)
            """,
            (name, email, department)
        )


def delete_employee(employee_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM employees WHERE id = ?",
            (employee_id,)
        )
