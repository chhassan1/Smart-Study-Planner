# DueNorth

Smart Study Planner with verified answers (project B02, Introduction to AI).

## Problem
Students juggle deadlines with limited daily time, and need answers they can trace back to their own course notes.

## Features
- Add and delete study tasks
- Build a plan with constraint satisfaction and backtracking
- Save, reopen and download plans
- Ask questions about a PDF and get sentences from it with page numbers

## Technology
Python, Streamlit, SQLite, PyMuPDF, sentence-transformers (all-MiniLM-L6-v2), FAISS, pytest.

## Install and run

    git clone https://github.com/chhassan1/Smart-Study-Planner.git
    cd Smart-Study-Planner
    pip install -r requirements.txt
    streamlit run app/streamlit_app.py

The first question downloads the embedding model, so it needs internet.

## Test and evaluate

    python -m pytest -q
    python evaluation/evaluate.py

Results: docs/evaluation_results.md

## Documentation
FLOW.md, DECISIONS.md, AGENTS.md, AI_USAGE.md, CONTRIBUTING.md, REFLECTION.md

## Limitations
- All visitors share one database. Data on the hosted app can be lost on restart.
- Deadlines are a number of days and do not count down.
- A task cannot be split across days, or be longer than the daily limit.
- Every task deadline must fall within the available days.
- Answers are copied from the PDF and are not fact-checked.

## Team
Hassan Tariq and Ahad Ali
