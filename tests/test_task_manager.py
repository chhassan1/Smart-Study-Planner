
import sys
import os
import pytest

sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from modules.task_manager import validate_task


def test_valid_task():
    assert validate_task("Python Assignment", "Python", 2, 3) is True


def test_empty_task_name():
    with pytest.raises(ValueError):
        validate_task("", "Python", 2, 3)


def test_invalid_hours():
    with pytest.raises(ValueError):
        validate_task("Python Assignment", "Python", 0, 3)


def test_invalid_deadline():
    with pytest.raises(ValueError):
        validate_task("Python Assignment", "Python", 2, 0)
