import pytest

from modules import database_manager as db
from modules.plan_storage import save_plan, get_saved_plans

ITEMS = [{"task": "Python Assignment", "day": 1, "hours": 2.0}]


@pytest.fixture(autouse=True)
def temporary_database(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DATABASE_PATH", str(tmp_path / "test.db"))


def test_save_and_reopen_plan():
    plan_id = save_plan("Week 1", 7, 4, ITEMS)
    saved = get_saved_plans()

    assert saved[0]["id"] == plan_id
    assert saved[0]["name"] == "Week 1"
    assert saved[0]["items"] == ITEMS


def test_newest_plan_is_first():
    save_plan("Old", 7, 4, ITEMS)
    save_plan("New", 7, 4, ITEMS)

    assert [plan["name"] for plan in get_saved_plans()] == ["New", "Old"]


def test_invalid_plan_is_rejected():
    with pytest.raises(ValueError):
        save_plan("  ", 7, 4, ITEMS)

    with pytest.raises(ValueError):
        save_plan("Empty", 7, 4, [])

    assert get_saved_plans() == []
