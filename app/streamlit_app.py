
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

from modules.database_manager import get_tasks


st.set_page_config(
    page_title="Smart Study Planner",
    page_icon="📚",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
.block-container {
    padding-top: 2rem;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"],
[data-testid="stMetricDelta"] {
    color: #172554 !important;
}

[data-testid="stMetricLabel"] p {
    color: #475569 !important;
}
.answer-box {
    background-color: #eef6ff;
    padding: 22px;
    border-radius: 12px;
    border-left: 5px solid #2563eb;
    color: #172554;
}

[data-testid="stMetric"],
[data-testid="stMetric"] *,
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #000000 !important;
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] p,
[data-testid="stMetric"] div {
    color: #000000 !important;
}

</style>
""", unsafe_allow_html=True)


st.title("📚 Smart Study Planner")
st.caption("Your personal AI-powered study management assistant.")

st.sidebar.title("📚 Study Planner")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add Study Tasks", "Study Planner", "Ask AI"]
)

st.sidebar.markdown("---")
st.sidebar.info("Organize your studies. Plan smarter. Learn better.")
st.sidebar.caption("Smart Study Planner | BS AI Project")


if page == "Dashboard":

    st.header("Welcome to Your Dashboard")
    st.write("Track your study tasks and manage your learning.")

    tasks = get_tasks()

    total_tasks = len(tasks)
    total_hours = sum(float(task[3]) for task in tasks)

    col1, col2, col3 = st.columns(3)

    col1.metric("📌 Total Tasks", total_tasks)
    col2.metric("⏱️ Study Hours", f"{total_hours:g}")
    col3.metric("🤖 AI Features", "3")

    st.markdown("---")
    st.subheader("Your Saved Tasks")

    if tasks:
        for task in tasks:
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                col1.write(f"**{task[1]}**")
                col1.caption(f"Subject: {task[2]}")

                col2.write(f"**{task[3]} hours**")
                col2.caption(f"Deadline: {task[4]} days")
    else:
        st.info("No tasks added yet. Go to Add Study Tasks to begin.")


elif page == "Add Study Tasks":

    st.header("➕ Add a New Study Task")
    st.write("Enter your assignment or study task details.")

    with st.form("task_form"):

        name = st.text_input("Task Name")
        subject = st.text_input("Subject")

        hours = st.number_input(
            "Required Study Hours",
            min_value=0.5,
            value=2.0,
            step=0.5
        )

        deadline = st.number_input(
            "Deadline (days from today)",
            min_value=1,
            value=3,
            step=1
        )

        submitted = st.form_submit_button(
            "Save Study Task",
            use_container_width=True
        )

        if submitted:
            try:
                result = add_study_task(
                    name, subject, hours, int(deadline)
                )
                st.success(result)
            except Exception as e:
                st.error(str(e))


elif page == "Study Planner":

    st.header("📅 AI Study Planner")
    st.write("Generate a feasible schedule using the CSP scheduling algorithm.")

    col1, col2 = st.columns(2)

    with col1:
        available_days = st.number_input(
            "Available Days",
            min_value=1,
            value=7
        )

    with col2:
        max_hours = st.number_input(
            "Maximum Study Hours Per Day",
            min_value=1,
            max_value=10,
            value=4
        )

    if st.button("Generate My Study Plan", use_container_width=True):

        try:
            plan = create_study_plan(
                int(available_days),
                int(max_hours)
            )

            if plan:
                st.success("Your study plan is ready!")

                for item in plan:
                    with st.container(border=True):
                        st.write(f"📅 **Day {item['day']}**")
                        st.write(f"Task: {item['task']}")
                        st.write(f"Study Time: {item['hours']} hours")

            else:
                st.warning(
                    "No feasible study plan found. "
                    "Check your deadlines and available hours."
                )

        except Exception as e:
            st.error(str(e))


elif page == "Ask AI":

    st.header("🤖 Ask AI From Your Study Notes")

    st.write(
        "Upload your course PDF and ask questions. "
        "The system retrieves relevant information and shows its sources."
    )

    uploaded_file = st.file_uploader(
        "Upload Your Study Material (PDF)",
        type=["pdf"]
    )

    question = st.text_input(
        "Ask your question",
        placeholder="Example: What is Artificial Intelligence?"
    )

    if st.button("🔍 Get Verified Answer", use_container_width=True):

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

                    temp_file.write(uploaded_file.getvalue())
                    pdf_path = temp_file.name

                with st.spinner("AI is searching your study material..."):

                    result = answer_study_question(
                        pdf_path,
                        question
                    )

                st.markdown("---")
                st.subheader("📖 Verified Answer")

                if result["sources"]:

                    st.markdown(
                        f'<div class="answer-box">'
                        f'{result["answer"]}'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                    st.subheader("📚 Answer Sources")

                    for source in result["sources"]:

                        with st.container(border=True):

                            st.write(
                                f"**PDF Page {source['page']}**"
                            )

                            score = source["similarity"]

                            st.write(
                                f"Similarity Score: {score:.3f}"
                            )

                            st.progress(
                                min(max(float(score), 0.0), 1.0)
                            )

                    st.caption(
                        "Answers are extracted from your uploaded "
                        "study material, not independently verified facts."
                    )

                else:
                    st.warning(result["answer"])

            except Exception as e:
                st.error(f"Something went wrong: {e}")

            finally:
                if pdf_path and os.path.exists(pdf_path):
                    os.remove(pdf_path)


