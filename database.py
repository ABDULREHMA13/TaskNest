import csv
import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tasknest.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the tasks table if it does not already exist."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                priority INTEGER NOT NULL,
                due_date TEXT,
                is_done BOOLEAN NOT NULL DEFAULT 0
            )
            """
        )
        conn.commit()


def add_task(title: str, category: str, priority: int, due_date: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO tasks (title, category, priority, due_date, is_done)
            VALUES (?, ?, ?, ?, 0)
            """,
            (title, category, priority, due_date),
        )
        conn.commit()


def update_task(task_id: int, title: str, category: str, priority: int, due_date: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE tasks
            SET title = ?, category = ?, priority = ?, due_date = ?
            WHERE id = ?
            """,
            (title, category, priority, due_date, task_id),
        )
        conn.commit()


def toggle_task_done(task_id: int, is_done: bool) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE tasks SET is_done = ? WHERE id = ?",
            (1 if is_done else 0, task_id),
        )
        conn.commit()


def delete_task(task_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()


def fetch_tasks(filter_mode: str = "All", search_query: str = "") -> list[sqlite3.Row]:
    today = datetime.now().strftime("%Y-%m-%d")
    query = "SELECT * FROM tasks WHERE 1=1"
    params: list[object] = []

    if filter_mode == "Today":
        query += " AND due_date = ? AND is_done = 0"
        params.append(today)
    elif filter_mode == "Upcoming":
        query += " AND due_date > ? AND is_done = 0"
        params.append(today)
    elif filter_mode == "Completed":
        query += " AND is_done = 1"
    elif filter_mode in ("Work", "Personal", "Study"):
        query += " AND category = ?"
        params.append(filter_mode)

    if search_query.strip():
        query += " AND title LIKE ?"
        params.append(f"%{search_query.strip()}%")

    query += " ORDER BY is_done ASC, priority DESC, due_date ASC"

    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def export_to_csv(filepath: str) -> None:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, category, priority, due_date, is_done FROM tasks ORDER BY id ASC"
        ).fetchall()

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "title", "category", "priority", "due_date", "is_done"])
        for row in rows:
            writer.writerow(
                [row["id"], row["title"], row["category"], row["priority"], row["due_date"], row["is_done"]]
            )
