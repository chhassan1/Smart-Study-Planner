# System flow

## Architecture

```mermaid
flowchart TD
    U[Student] --> UI[Streamlit app: app/streamlit_app.py]
    UI --> A[Connector: modules/study_agent.py]
    A --> V[Task validation: task_manager.py]
    V --> DB[(SQLite: tasks)]
    A --> S[CSP scheduler: scheduler.py]
    DB --> S
    S --> UI
    UI --> PS[plan_storage.py]
    PS --> SP[(SQLite: saved_plans)]
    A --> R[rag_engine.py]
    R --> E[PyMuPDF text, MiniLM embeddings, FAISS index]
    E --> UI
```

The dashboard also reads and deletes tasks directly through database_manager.py.

## Tasks
1. The form sends name, subject, hours and deadline to the connector.
2. The values are validated and saved in SQLite.

## Study plan
1. The scheduler reads all tasks, available days and the daily hour limit.
2. It orders tasks by earliest deadline, then by most hours.
3. It tries each day up to the deadline and backtracks when a later task cannot fit.
4. The plan stays in the browser session. Save Study Plan stores it in SQLite.

## Questions
1. Text is extracted from the uploaded PDF, page by page, and split into chunks.
2. Chunks and the question become embeddings (all-MiniLM-L6-v2).
3. FAISS returns the three closest chunks. Scores below 0.35 are rejected.
4. Up to two matching sentences are copied into the answer, with page numbers.
5. The temporary PDF copy is deleted.

No language model writes new text.

## Course topics

| Topic | Where | Evidence |
|---|---|---|
| Constraint satisfaction with backtracking | modules/scheduler.py | tests/test_scheduler.py, docs/evaluation_results.md |
| Agents and PEAS | modules/study_agent.py | Table below |
| Language models as components (embedding retrieval) | modules/rag_engine.py | tests/test_rag_engine.py, docs/evaluation_results.md |

## PEAS

| Part | DueNorth |
|---|---|
| Performance | Tasks fit their deadlines and daily limit; answers come from the notes or are refused |
| Environment | The student, the saved tasks and the uploaded PDF |
| Actuators | Saves and deletes tasks, shows plans and answers |
| Sensors | Form inputs, buttons, file upload and database reads |

The agent is a simple connector that acts on user requests. It does not set its own goals or learn.
