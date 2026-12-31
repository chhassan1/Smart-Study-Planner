"""Compare DueNorth with simple baselines and save the real results."""
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pymupdf
from modules.keyword_search import keyword_search
from modules.rag_engine import (
    extract_text_from_pdf, chunk_text, build_search_engine,
    search_notes, get_verified_answer
)
from modules.scheduler import schedule_tasks

# Small notes written for this test, one topic per page
NOTES = [
    "Intelligent agents perceive their environment through sensors and act on it through actuators.",
    "A constraint satisfaction problem has variables, domains and constraints that every solution must satisfy.",
    "Backtracking search assigns one variable at a time and undoes a choice when it leads to a dead end.",
    "Breadth first search explores all nodes at one depth before moving to the next depth.",
    "A star search orders nodes by path cost so far plus a heuristic estimate to the goal.",
    "A Bayesian network represents probabilistic dependencies between random variables as a directed acyclic graph.",
    "Minimax chooses a move assuming the opponent will always play to minimise your score.",
    "Retrieval augmented generation first finds relevant documents and then bases the answer on them.",
]

# (question, correct page); None means the notes do not contain the answer
QUESTIONS = [
    ("What do intelligent agents use to perceive their environment?", 1),
    ("How can a robot sense the world around it?", 1),
    ("What is a constraint satisfaction problem?", 2),
    ("What does backtracking search do at a dead end?", 3),
    ("Which search visits every node level by level?", 4),
    ("How does A star search order nodes?", 5),
    ("What does a Bayesian network represent?", 6),
    ("How does a game player plan against a rival?", 7),
    ("What does retrieval augmented generation do first?", 8),
    ("How do I cook rice?", None),
    ("Who won the football world cup?", None),
    ("What is the capital of France?", None),
]


def make_pdf():
    path = ROOT / "data" / "sample_materials" / "evaluation_notes.pdf"
    document = pymupdf.open()
    for text in NOTES:
        page = document.new_page()
        page.insert_textbox(pymupdf.Rect(50, 50, 550, 750), text, fontsize=12)
    document.save(path)
    document.close()
    return path


def evaluate_search():
    chunks = chunk_text(extract_text_from_pdf(str(make_pdf())))
    model, index = build_search_engine(chunks)
    rows, samples = [], []
    score = {"keyword_page": 0, "faiss_page": 0, "keyword_refuse": 0,
             "system_refuse": 0, "system_page": 0}
    times = {"keyword": 0.0, "faiss": 0.0}

    for question, expected in QUESTIONS:
        start = time.perf_counter()
        keyword = keyword_search(question, chunks, top_k=1)
        times["keyword"] += time.perf_counter() - start

        start = time.perf_counter()
        faiss_hits = search_notes(question, chunks, model, index, top_k=1)
        times["faiss"] += time.perf_counter() - start

        result = get_verified_answer(question, chunks, model, index)
        cited = [source["page"] for source in result["sources"]]
        keyword_page = keyword[0]["page"] if keyword else None
        faiss_page = faiss_hits[0]["page"] if faiss_hits else None

        if expected is None:
            score["keyword_refuse"] += keyword_page is None
            score["system_refuse"] += not cited
        else:
            score["keyword_page"] += keyword_page == expected
            score["faiss_page"] += faiss_page == expected
            score["system_page"] += expected in cited

        rows.append(f"| {question} | {expected or 'none'} | {keyword_page or 'none'} "
                    f"| {faiss_page or 'none'} | {cited or 'refused'} |")
        samples.append(f"**Input:** {question}\n\n**Output:** {result['answer']}\n\n"
                       f"**Cited pages:** {cited or 'none'}\n")

    yes = sum(e is not None for _, e in QUESTIONS)
    no = len(QUESTIONS) - yes
    summary = [
        "## Search and answers",
        "",
        "| Measure | Keyword baseline | DueNorth |",
        "|---|---|---|",
        f"| Correct top page (FAISS retrieval) | {score['keyword_page']}/{yes} | {score['faiss_page']}/{yes} |",
        f"| Correct page cited in final answer | not applicable | {score['system_page']}/{yes} |",
        f"| Refused unanswerable questions | {score['keyword_refuse']}/{no} | {score['system_refuse']}/{no} |",
        f"| Average search time (ms) | {times['keyword'] / len(QUESTIONS) * 1000:.2f} "
        f"| {times['faiss'] / len(QUESTIONS) * 1000:.2f} |",
        "",
        "| Question | Expected | Keyword page | FAISS page | Final answer cites |",
        "|---|---|---|---|---|",
        *rows,
    ]
    return summary, samples


def greedy_schedule(tasks, days, limit):
    """Baseline: take tasks in the order added, use the first day that fits."""
    used = {day: 0 for day in range(1, days + 1)}
    plan = []
    for task in tasks:
        for day in range(1, task["deadline"] + 1):
            if used[day] + task["hours"] <= limit:
                used[day] += task["hours"]
                plan.append({"task": task["name"], "day": day, "hours": task["hours"]})
                break
        else:
            return None
    return plan


def evaluate_scheduler(trials=500):
    random.seed(42)
    greedy_ok = csp_ok = 0
    for _ in range(trials):
        tasks = [
            {"name": f"T{i}", "hours": random.randint(1, 4),
             "deadline": random.randint(1, 5)}
            for i in range(random.randint(3, 8))
        ]
        greedy_ok += greedy_schedule(tasks, 5, 4) is not None
        csp_ok += schedule_tasks(tasks, 5, 4) is not None

    example = [{"name": "Reading", "hours": 2, "deadline": 2},
               {"name": "Assignment", "hours": 4, "deadline": 1}]
    summary = [
        "## Scheduling",
        "",
        f"{trials} random cases (seed 42): 5 days, 4 hours per day, 3 to 8 tasks.",
        "",
        "| Method | Cases with a feasible plan |",
        "|---|---|",
        f"| Greedy, in the order added | {greedy_ok}/{trials} |",
        f"| CSP backtracking | {csp_ok}/{trials} |",
    ]
    sample = (f"**Input:** {example}, 4 hours per day\n\n"
              f"**Greedy output:** {greedy_schedule(example, 2, 4)}\n\n"
              f"**CSP output:** {schedule_tasks(example, 2, 4)}\n")
    return summary, sample


if __name__ == "__main__":
    search, search_samples = evaluate_search()
    schedule, schedule_sample = evaluate_scheduler()
    limits = [
        "## Limitations",
        "",
        "- The test notes, questions and script were written by an AI assistant (Claude) for this project.",
        "- The set is very small, and each page holds one short topic.",
        "- A page match does not prove that the answer is factually correct.",
        "- The scheduler cannot split a task across days.",
    ]
    report = "\n".join(["# Evaluation results", "", *schedule, "", *search, "", *limits]) + "\n"
    (ROOT / "docs" / "evaluation_results.md").write_text(report)
    (ROOT / "docs" / "sample_inputs_outputs.md").write_text(
        "# Sample inputs and outputs\n\n## Scheduling\n\n" + schedule_sample
        + "\n## Questions\n\n" + "\n".join(search_samples))
    print(report)
