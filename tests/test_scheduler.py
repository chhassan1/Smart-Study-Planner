
import sys
import os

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

    result = schedule_tasks(
        tasks,
        available_days=3,
        max_daily_hours=4
    )

    assert result is not None
    assert len(result) == len(tasks)

    daily_totals = {}

    for item in result:
        day = item["day"]

        daily_totals[day] = (
            daily_totals.get(day, 0) + item["hours"]
        )

        assert day <= item["day"]

    for hours in daily_totals.values():
        assert hours <= 4
