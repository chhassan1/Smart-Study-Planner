
import sys
import os
import pytest

sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from modules.scheduler import schedule_tasks


def test_valid_schedule():
    tasks = [
        {"name": "Python", "hours": 2, "deadline": 2},
        {"name": "Math", "hours": 3, "deadline": 3},
        {"name": "AI", "hours": 2, "deadline": 2}
    ]

    result = schedule_tasks(tasks, 3, 4)

    assert result is not None
    assert len(result) == len(tasks)

    deadlines = {task["name"]: task["deadline"] for task in tasks}
    daily_totals = {}

    for item in result:
        assert item["day"] <= deadlines[item["task"]]

        day = item["day"]
        daily_totals[day] = daily_totals.get(day, 0) + item["hours"]

    assert all(hours <= 4 for hours in daily_totals.values())


def test_impossible_schedule():
    tasks = [
        {"name": "Python", "hours": 3, "deadline": 1},
        {"name": "Math", "hours": 3, "deadline": 1}
    ]

    result = schedule_tasks(tasks, 1, 4)

    assert result is None


def test_invalid_deadline():
    tasks = [
        {"name": "AI", "hours": 2, "deadline": 5}
    ]

    with pytest.raises(ValueError):
        schedule_tasks(tasks, 3, 4)
