
import sys
import os
import pytest

sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

import modules.database_manager as db


def test_add_and_get_task(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    db.create_database()

    db.add_task("Python Assignment", "Python", 2, 3)

    tasks = db.get_tasks()

    assert len(tasks) == 1
    assert tasks[0][1] == "Python Assignment"
    assert tasks[0][2] == "Python"
    assert tasks[0][3] == 2.0
    assert tasks[0][4] == 3


def test_invalid_task(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"
    monkeypatch.setattr(db, "DATABASE_PATH", str(test_db))

    with pytest.raises(ValueError):
        db.add_task("", "Python", 2, 3)

    with pytest.raises(ValueError):
        db.add_task("Assignment", "Python", 0, 3)


def test_delete_task_removes_only_that_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", str(tmp_path / "test.db"))

    db.add_task("First", "Python", 2, 3)
    db.add_task("Second", "AI", 1, 4)
    first_id = db.get_tasks()[0][0]

    assert db.delete_task(first_id) is True
    assert [task[1] for task in db.get_tasks()] == ["Second"]


def test_delete_missing_task(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", str(tmp_path / "test.db"))

    assert db.delete_task(999) is False
