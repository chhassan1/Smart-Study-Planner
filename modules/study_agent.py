
from modules.task_manager import validate_task
from modules.database_manager import add_task, get_tasks
from modules.scheduler import schedule_tasks
from modules.rag_engine import (
    extract_text_from_pdf,
    chunk_text,
    build_search_engine,
    get_verified_answer
)


def add_study_task(name, subject, hours, deadline):
    """Validate and save a study task."""

    validate_task(name, subject, hours, deadline)

    return add_task(name, subject, hours, deadline)


def create_study_plan(available_days, max_daily_hours=4):
    """Create a study plan using the CSP scheduler."""

    saved_tasks = get_tasks()

    if not saved_tasks:
        return None

    tasks = [
        {
            "name": task[1],
            "hours": task[3],
            "deadline": task[4]
        }
        for task in saved_tasks
    ]

    return schedule_tasks(
        tasks,
        available_days,
        max_daily_hours
    )


def answer_study_question(pdf_path, question):
    """Retrieve a grounded answer from uploaded PDF notes."""

    pages = extract_text_from_pdf(pdf_path)
    chunks = chunk_text(pages)

    model, index = build_search_engine(chunks)

    return get_verified_answer(
        question,
        chunks,
        model,
        index
    )
