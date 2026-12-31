# Evaluation results

## Scheduling

500 random cases (seed 42): 5 days, 4 hours per day, 3 to 8 tasks.

| Method | Cases with a feasible plan |
|---|---|
| Greedy, in the order added | 134/500 |
| CSP backtracking | 290/500 |

## Search and answers

| Measure | Keyword baseline | DueNorth |
|---|---|---|
| Correct top page (FAISS retrieval) | 6/9 | 9/9 |
| Correct page cited in final answer | not applicable | 8/9 |
| Refused unanswerable questions | 1/3 | 3/3 |
| Average search time (ms) | 0.12 | 16.18 |

| Question | Expected | Keyword page | FAISS page | Final answer cites |
|---|---|---|---|---|
| What do intelligent agents use to perceive their environment? | 1 | 1 | 1 | [1] |
| How can a robot sense the world around it? | 1 | 3 | 1 | [1] |
| What is a constraint satisfaction problem? | 2 | 2 | 2 | [2] |
| What does backtracking search do at a dead end? | 3 | 3 | 3 | [3, 4] |
| Which search visits every node level by level? | 4 | 5 | 4 | [5, 4] |
| How does A star search order nodes? | 5 | 5 | 5 | [5, 4] |
| What does a Bayesian network represent? | 6 | 6 | 6 | [6] |
| How does a game player plan against a rival? | 7 | 2 | 7 | refused |
| What does retrieval augmented generation do first? | 8 | 8 | 8 | [8] |
| How do I cook rice? | none | none | 1 | refused |
| Who won the football world cup? | none | 4 | 8 | refused |
| What is the capital of France? | none | 4 | 2 | refused |

## Limitations

- The test notes, questions and script were written by an AI assistant (Claude) for this project.
- The set is very small, and each page holds one short topic.
- A page match does not prove that the answer is factually correct.
- The scheduler cannot split a task across days.
