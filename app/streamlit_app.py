
import streamlit as st
import os
import html
import sys
import tempfile

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from modules.study_agent import (
    add_study_task,
    create_study_plan,
    answer_study_question
)

from modules.database_manager import get_tasks, delete_task
from modules.plan_storage import save_plan, get_saved_plans


st.set_page_config(
    page_title="DueNorth",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================
# CUSTOM WEBSITE DESIGN
# =========================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap');

html, body, p, label, input, textarea, button, h1, h2, h3, div.brand {
    font-family: 'Manrope', sans-serif !important;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1150px; padding-top: 3.5rem; }

.brand { font-size: 1.4rem; font-weight: 700; padding-top: 6px; }
.hero { margin: 26px 0 22px 0; }
.hero h1 { font-size: 2.3rem; font-weight: 500; padding: 0; }
.hero p { margin: 4px 0 0 0; color: #A5A5B0; }
.section-heading { font-size: 1.15rem; font-weight: 600; margin: 26px 0 12px 0; }

/* Top navigation as pills */
[data-testid="stRadio"] div[role="radiogroup"] {
    gap: 8px; flex-wrap: wrap; justify-content: flex-end;
}
[data-testid="stRadio"] div[role="radiogroup"] label {
    background: #1C1C23; border-radius: 999px; padding: 8px 16px; margin: 0;
}
[data-testid="stRadioOption"] > div > div:first-child {
    display: none;
}
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: #F4F4F6;
}
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p {
    color: #0C0C10;
}
[data-testid="stRadio"] div[role="radiogroup"] label:focus-within {
    outline: 2px solid #9D8CFF;
}

.stButton button, .stFormSubmitButton button, .stDownloadButton button {
    background: #F4F4F6; border: none; border-radius: 999px; min-height: 42px;
}
.stButton button p, .stFormSubmitButton button p, .stDownloadButton button p {
    color: #0C0C10; font-weight: 600;
}
.stButton button:hover, .stFormSubmitButton button:hover,
.stDownloadButton button:hover { background: #D9D4FF; }

[data-testid="stForm"] {
    background: #16161C; border: 1px solid #2C2C36;
    border-radius: 20px; padding: 22px;
}

.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }
.card { background: #16161C; border-radius: 20px; padding: 22px; }
.card .label { color: #A5A5B0; font-size: 0.95rem; }
.card .big { font-size: 2.6rem; font-weight: 600; line-height: 1.3; }
.card.accent { background: #9D8CFF; color: #0C0C10; }
.card.accent .label { color: #0C0C10; }
.row { display: flex; justify-content: space-between; gap: 12px; margin-top: 12px; }
.track { background: #2C2C36; border-radius: 99px; height: 8px; margin-top: 6px; }
.fill { background: #9D8CFF; border-radius: 99px; height: 8px; }
.footer { text-align: center; font-size: 0.85rem; color: #A5A5B0; padding-top: 32px; }
</style>
""", unsafe_allow_html=True)


# =========================
# TOP NAVIGATION
# =========================

brand_col, nav_col = st.columns([1, 4])

brand_col.markdown('<div class="brand">DueNorth</div>', unsafe_allow_html=True)

page = nav_col.radio(
    "Menu",
    ["Dashboard", "Add Study Tasks", "Study Planner", "Saved Plans", "Ask AI"],
    horizontal=True,
    label_visibility="collapsed"
)


# =========================
# HELPERS
# =========================

def show_plan(items, max_hours):
    """Show a plan as one card per day."""
    for day in sorted({item["day"] for item in items}):
        day_items = [i for i in items if i["day"] == day]
        used = sum(i["hours"] for i in day_items)

        with st.container(border=True):
            day_col, task_col = st.columns([1, 3])
            day_col.markdown(f"**Day {day}**")
            day_col.caption(f"{used:g} of {max_hours} hours")
            day_col.progress(min(used / max_hours, 1.0))

            for item in day_items:
                task_col.markdown(
                    f"**{item['task']}** ({item['hours']:g} hours)"
                )


def plan_as_text(title, items):
    """Turn a plan into plain text for download."""
    lines = [title, ""]
    for item in sorted(items, key=lambda i: i["day"]):
        lines.append(
            f"Day {item['day']}: {item['task']} ({item['hours']:g} hours)"
        )
    return "\n".join(lines)


# =========================
# DASHBOARD
# =========================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Your study overview</h1>
        <p>What is on your plate and what is due first.</p>
    </div>
    """, unsafe_allow_html=True)

    tasks = get_tasks()

    if tasks:

        total_hours = sum(float(task[3]) for task in tasks)
        soonest = min(tasks, key=lambda task: task[4])

        subjects = {}
        for task in tasks:
            subjects[task[2]] = subjects.get(task[2], 0) + float(task[3])

        bars = ""
        for subject, hours in sorted(subjects.items(), key=lambda s: -s[1]):
            share = hours / total_hours * 100 if total_hours else 0
            bars += (
                f'<div class="row"><span>{html.escape(str(subject))}</span>'
                f'<span>{hours:g} h</span></div>'
                f'<div class="track"><div class="fill" style="width:{share:.0f}%">'
                '</div></div>'
            )

        st.markdown(
            '<div class="grid">'
            '<div class="card"><div class="label">Total study hours</div>'
            f'<div class="big">{total_hours:g}</div>'
            f'<div class="label">across {len(tasks)} task(s)</div></div>'
            '<div class="card accent"><div class="label">Due first</div>'
            f'<div class="big">{soonest[4]} days</div>'
            f'<div class="label">{html.escape(str(soonest[1]))}</div></div>'
            '<div class="card"><div class="label">Hours by subject</div>'
            f'{bars}</div>'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-heading">Your tasks</div>',
            unsafe_allow_html=True
        )

        for task in sorted(tasks, key=lambda task: task[4]):

            with st.container(border=True):

                info, hours_col, due_col, action_col = st.columns([4, 1, 1, 1])

                info.markdown(f"**{task[1]}**")
                info.caption(task[2])

                hours_col.caption("Hours")
                hours_col.markdown(f"**{task[3]:g}**")

                due_col.caption("Deadline")
                due_col.markdown(f"**{task[4]} days**")

                if action_col.button("Delete", key=f"delete_{task[0]}"):
                    st.session_state["confirm_delete"] = task[0]
                    st.rerun()

                if st.session_state.get("confirm_delete") == task[0]:
                    st.warning("Delete this task? This cannot be undone.")
                    yes_col, no_col = st.columns(2)

                    if yes_col.button("Yes, delete", key=f"yes_{task[0]}"):
                        delete_task(task[0])
                        del st.session_state["confirm_delete"]
                        st.rerun()

                    if no_col.button("Cancel", key=f"no_{task[0]}"):
                        del st.session_state["confirm_delete"]
                        st.rerun()

    else:

        st.info("No tasks yet. Open Add Study Tasks to create your first one.")


# =========================
# ADD STUDY TASKS
# =========================

elif page == "Add Study Tasks":

    st.markdown("""
    <div class="hero">
        <h1>Add a task</h1>
        <p>Enter the work, the hours it needs and its deadline.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("task_form"):

        name = st.text_input(
            "Task Name",
            placeholder="Example: Python Assignment"
        )

        subject = st.text_input(
            "Subject",
            placeholder="Example: Artificial Intelligence"
        )

        col1, col2 = st.columns(2)

        with col1:
            hours = st.number_input(
                "Required Study Hours",
                min_value=0.5,
                value=2.0,
                step=0.5
            )

        with col2:
            deadline = st.number_input(
                "Deadline (days from today)",
                min_value=1,
                value=3,
                step=1
            )

        submitted = st.form_submit_button(
            "Save task",
            use_container_width=True
        )

        if submitted:

            try:
                result = add_study_task(
                    name,
                    subject,
                    hours,
                    int(deadline)
                )

                st.success(result)

            except Exception as e:
                st.error(str(e))


# =========================
# STUDY PLANNER
# =========================

elif page == "Study Planner":

    st.markdown("""
    <div class="hero">
        <h1>Study Planner</h1>
        <p>Fit your tasks into the days and hours you have.</p>
    </div>
    """, unsafe_allow_html=True)

    saved = st.session_state.get("plan")

    # Restore the last settings after visiting another page
    st.session_state.setdefault("days_input", saved["days"] if saved else 7)
    st.session_state.setdefault("hours_input", saved["max_hours"] if saved else 4)

    with st.form("planner_form"):

        col1, col2 = st.columns(2)
        available_days = col1.number_input(
            "Available days", min_value=1, step=1, key="days_input"
        )
        max_hours = col2.number_input(
            "Maximum hours per day", min_value=1, max_value=10, step=1,
            key="hours_input"
        )
        generate = st.form_submit_button(
            "Generate plan", use_container_width=True
        )

    if generate:

        st.session_state.pop("plan", None)

        try:
            items = create_study_plan(int(available_days), int(max_hours))

            if items:
                st.session_state["plan"] = {
                    "items": items,
                    "days": int(available_days),
                    "max_hours": int(max_hours),
                    "tasks": get_tasks()
                }
            elif not get_tasks():
                st.info("Add a task first, then generate your plan.")
            else:
                st.warning(
                    "No feasible study plan found. "
                    "Check your deadlines and available hours."
                )

        except Exception as e:
            st.error(str(e))

    current = st.session_state.get("plan")

    if current:

        st.markdown(
            '<div class="section-heading">Your current plan</div>',
            unsafe_allow_html=True
        )

        if current["tasks"] != get_tasks():
            st.warning(
                "Your tasks changed after this plan was made. "
                "Generate it again to update it."
            )

        show_plan(current["items"], current["max_hours"])

        if current.get("saved_id"):
            st.success("Plan saved. Open Saved Plans to see it.")

        else:
            plan_name = st.text_input(
                "Plan name", value="My study plan", key="plan_name"
            )

            if st.button("Save Study Plan", use_container_width=True):
                try:
                    current["saved_id"] = save_plan(
                        plan_name, current["days"],
                        current["max_hours"], current["items"]
                    )
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not save the plan: {e}")


# =========================
# SAVED PLANS
# =========================

elif page == "Saved Plans":

    st.markdown("""
    <div class="hero">
        <h1>Saved Plans</h1>
        <p>Reopen or download your earlier study plans.</p>
    </div>
    """, unsafe_allow_html=True)

    st.caption(
        "Saved plans are visible to everyone using this app and can be lost "
        "when it restarts. Download any plan you want to keep."
    )

    plans = get_saved_plans()

    if not plans:
        st.info("No saved plans yet. Make one in Study Planner and save it.")

    for plan in plans:
        with st.expander(f"{plan['name']} (saved {plan['created_at']})"):
            st.caption(
                f"{plan['days']} available days, up to "
                f"{plan['max_hours']} hours per day. "
                "Day 1 is the day the plan was made."
            )
            show_plan(plan["items"], plan["max_hours"])
            st.download_button(
                "Download plan",
                data=plan_as_text(plan["name"], plan["items"]),
                file_name=f"study_plan_{plan['id']}.txt",
                mime="text/plain",
                key=f"download_{plan['id']}"
            )


# =========================
# ASK AI
# =========================

elif page == "Ask AI":

    st.markdown("""
    <div class="hero">
        <h1>Ask AI</h1>
        <p>Find answers inside your own PDF notes.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):

        uploaded_file = st.file_uploader("Your notes (PDF)", type=["pdf"])

        question = st.text_input(
            "Your question",
            placeholder="Example: What is Artificial Intelligence?"
        )

        ask = st.button("Find answer", use_container_width=True)

    if ask:

        st.session_state.pop("answer", None)

        if uploaded_file is None:
            st.warning("Please upload a PDF first.")

        elif not question.strip():
            st.warning("Please enter a question.")

        else:
            pdf_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=".pdf"
                ) as temp_file:
                    temp_file.write(uploaded_file.getvalue())
                    pdf_path = temp_file.name

                with st.spinner("Searching your notes..."):
                    result = answer_study_question(pdf_path, question)

                st.session_state["answer"] = {
                    "question": question,
                    "file": uploaded_file.name,
                    "result": result
                }

            except Exception as e:
                st.error(f"Something went wrong: {e}")

            finally:
                if pdf_path and os.path.exists(pdf_path):
                    os.remove(pdf_path)

    last = st.session_state.get("answer")

    if last:

        result = last["result"]

        st.markdown(
            '<div class="section-heading">Answer from your notes</div>',
            unsafe_allow_html=True
        )
        st.caption(f"Question: {last['question']} | File: {last['file']}")

        if result["sources"]:

            with st.container(border=True):
                st.markdown(result["answer"])

            st.markdown("**Sources**")

            for source in result["sources"]:
                st.caption(
                    f"PDF page {source['page']}, "
                    f"match score {float(source['similarity']):.2f}"
                )

            st.caption(
                "These sentences are copied from your PDF. "
                "They are not independently fact-checked."
            )

        else:
            st.warning(result["answer"])


# =========================
# FOOTER
# =========================

st.markdown(
    '<div class="footer">DueNorth</div>',
    unsafe_allow_html=True
)
