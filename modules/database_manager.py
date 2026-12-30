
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
