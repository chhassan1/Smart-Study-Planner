# Instructions for AI coding agents

## Project
DueNorth is a Streamlit study planner with PDF question answering.

## Structure
- app/: user interface
- modules/: scheduler, storage, retrieval and connector
- tests/: pytest tests
- evaluation/: baseline comparison
- docs/: results and samples

## Conventions
- Use simple Python with short docstrings.
- Keep database code in modules/, not in the interface.
- Tests must use a temporary database.

## Guidelines
- Read the code before changing it and keep changes small.
- Run python -m pytest -q before every commit.
- Check git status before every commit.

## Constraints
- Do not commit databases, backups, temporary PDFs or secrets.
- Do not claim answers are verified facts.
- Do not invent evaluation results.
