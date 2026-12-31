# Decisions

Trade-offs recorded on 31 December 2026.

| Decision | Why | Alternative | Trade-off |
|---|---|---|---|
| Backtracking CSP scheduler | Undoes bad choices to satisfy deadlines and daily limits | Greedy filling | Can become slow with many tasks |
| Earliest deadline first ordering | Places the most urgent tasks first | Order added | Does not balance work across days |
| MiniLM embeddings with FAISS | Finds meaning, not only matching words | Keyword search | Slower and needs a model download |
| Copy sentences from the notes, no LLM writing | Answers can be traced to a page | LLM generated answers | Less natural, may refuse answerable questions |
| Similarity threshold of 0.35 | Rejects weakly related text | No threshold | A fixed value is not tuned for all notes |
| SQLite | No server or keys needed | Online database | Shared by all users, not durable on hosting |
| Separate saved_plans table | Leaves task data unchanged | Store plans with tasks | A saved plan does not update when tasks change |
| Streamlit | Web interface in Python | Command line or React | Limited control over layout |
