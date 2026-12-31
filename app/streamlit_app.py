
import streamlit as st
import os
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
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700&family=Source+Sans+3:wght@400;600;700&display=swap');

html, body, p, label, input, textarea, button {
    font-family: 'Source Sans 3', sans-serif;
}
h1, h2, h3, .brand, .section-heading {
    font-family: 'Bricolage Grotesque', sans-serif !important;
    color: #17233C;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1100px; padding-top: 3rem; }

.hero {
    border-bottom: 2px solid #17233C;
    padding-bottom: 14px;
    margin-bottom: 28px;
}
.hero h1 { font-size: 2.1rem; padding: 0 0 4px 0; }
.hero p { margin: 0; font-size: 1.05rem; }
.section-heading { font-size: 1.3rem; font-weight: 700; margin: 24px 0 12px 0; }

[data-testid="stMetric"], [data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid #C5CBD6;
    border-radius: 10px;
    padding: 20px;
}
.stButton button, .stFormSubmitButton button {
    background: #17233C;
    border: 1px solid #17233C;
    min-height: 44px;
}
.stButton button p, .stFormSubmitButton button p {
    color: #F6F7F9;
    font-weight: 600;
}
.stButton button:hover, .stFormSubmitButton button:hover {
    background: #2B3A5C;
    border-color: #2B3A5C;
}
.stButton button:focus-visible, .stFormSubmitButton button:focus-visible {
    outline: 3px solid #17233C;
    outline-offset: 2px;
}

.brand { font-size: 1.7rem; font-weight: 700; color: #F6F7F9; }
.footer { text-align: center; font-size: 0.85rem; padding-top: 32px; }
</style>
""", unsafe_allow_html=True)


# =========================
# SIDEBAR
# =========================

st.sidebar.markdown(
    '<div class="brand">DueNorth</div><p>Plan by deadline.</p>',
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "Menu",
    ["Dashboard", "Add Study Tasks", "Study Planner", "Saved Plans", "Ask AI"]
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
        <h1>Dashboard</h1>
        <p>Your study workload at a glance.</p>
    </div>
    """, unsafe_allow_html=True)

    tasks = get_tasks()
    total_hours = sum(float(task[3]) for task in tasks)

    col1, col2 = st.columns(2)
    col1.metric("Total tasks", len(tasks))
    col2.metric("Study hours", f"{total_hours:g}")

    st.markdown(
        '<div class="section-heading">Your tasks</div>',
        unsafe_allow_html=True
    )

    if tasks:

        for task in tasks:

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
        <h1>Your AI Study Assistant</h1>
        <p>Upload your course notes and ask questions. Get answers based on your own study material.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📄 Upload Your Study Material")

    st.write(
        "Upload a PDF document to start asking questions about your course."
    )

    uploaded_file = st.file_uploader(
        "Choose your PDF file",
        type=["pdf"]
    )

    if uploaded_file:

        st.success(
            f"📎 File uploaded: {uploaded_file.name}"
        )

    st.markdown("---")

    st.subheader("💬 Ask Your Question")

    question = st.text_input(
        "Your question",
        placeholder="Example: What is Artificial Intelligence?"
    )

    if st.button(
        "✨ Get Verified Answer",
        use_container_width=True
    ):

        if uploaded_file is None:

            st.warning("Please upload a PDF first.")

        elif not question.strip():

            st.warning("Please enter a question.")

        else:

            pdf_path = None

            try:

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".pdf"
                ) as temp_file:

                    temp_file.write(
                        uploaded_file.getvalue()
                    )

                    pdf_path = temp_file.name

                with st.spinner(
                    "🔍 AI is searching your study material..."
                ):

                    result = answer_study_question(
                        pdf_path,
                        question
                    )

                st.markdown("---")

                st.subheader("📖 Verified Answer")

                if result["sources"]:

                    with st.container(border=True):

                        st.markdown(
                            '<div class="answer-box">',
                            unsafe_allow_html=True
                        )

                        st.markdown(result["answer"])

                        st.markdown(
                            '</div>',
                            unsafe_allow_html=True
                        )

                    st.markdown("---")

                    st.subheader("📚 Answer Sources")

                    for source in result["sources"]:

                        with st.container(border=True):

                            col1, col2 = st.columns([2, 1])

                            col1.markdown(
                                f"**📄 PDF Page {source['page']}**"
                            )

                            score = float(
                                source["similarity"]
                            )

                            col2.metric(
                                "Similarity Score",
                                f"{score:.3f}"
                            )

                            st.progress(
                                min(max(score, 0.0), 1.0)
                            )

                    st.caption(
                        "Answers are extracted from your uploaded "
                        "study material, not independently verified facts."
                    )

                else:

                    st.warning(result["answer"])

            except Exception as e:

                st.error(
                    f"Something went wrong: {e}"
                )

            finally:

                if pdf_path and os.path.exists(pdf_path):

                    os.remove(pdf_path)


# =========================
# FOOTER
# =========================

st.markdown(
    '<div class="footer">DueNorth</div>',
    unsafe_allow_html=True
)
