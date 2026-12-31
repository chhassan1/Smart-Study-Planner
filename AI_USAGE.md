# AI-assisted development

## Tools
- ChatGPT: used earlier in the project,
  including preparing the handoff document.
- Claude: on 31 December 2026 it inspected the
  repository and wrote the redesign, Delete task,
  saved plans, tests, evaluation and documentation.

## Representative prompts
- "Completely redesign the Dashboard, Add Study
  Tasks, Study Planner, and Ask AI sections."
- "Generated study plans should remain visible
  when I switch between tabs."
- "make my dashboard interface look like this"

## Strategy
Inspect first, work on a branch, run one Colab
cell at a time, check output, then commit.
The scheduler and retrieval code were kept.

## Challenges and corrections
- Colab preview kept loading because Streamlit
  rejected its address. An allowed origin fixed it.
- The local database was tracked by Git.
  We untracked it.
- Old sample notes had one sentence, so a new
  set with 12 questions was added.

## Validation
22 automated tests, manual browser checks and
docs/evaluation_results.md.
