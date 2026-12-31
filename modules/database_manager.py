
import sqlite3
import os

PROJECT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(
    PROJECT_PATH, "database", "study_planner.db"
)


def create_database():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_name TEXT NOT NULL,
            subject TEXT NOT NULL,
            hours REAL NOT NULL,
            deadline INTEGER NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    return "Database created successfully!"


def add_task(task_name, subject, hours, deadline):
    if not task_name.strip() or not subject.strip():
        raise ValueError("Task name and subject cannot be empty.")

    if hours <= 0 or deadline <= 0:
        raise ValueError("Hours and deadline must be positive.")

    create_database()

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO tasks (task_name, subject, hours, deadline)
        VALUES (?, ?, ?, ?)
    """, (task_name, subject, hours, deadline))

    connection.commit()
    connection.close()

    return "Task saved successfully!"


def get_tasks():
    create_database()

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM tasks ORDER BY id")
    tasks = cursor.fetchall()

    connection.close()

    return tasks


def delete_task(task_id):
    """Delete one task by its id. Return True if a task was removed."""
    create_database()

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    deleted = cursor.rowcount == 1

    connection.commit()
    connection.close()

    return deleted
