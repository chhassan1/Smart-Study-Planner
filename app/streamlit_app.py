
import streamlit as st
import os
import tempfile

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))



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

st.title("📚 Smart Study Planner")
st.write("Plan your studies and get answers from your course material.")

page = st.sidebar.selectbox(
    "Choose a Section",
    ["Dashboard", "Add Study Tasks", "Study Planner", "Ask AI"]
)

if page == "Dashboard":
    st.header("Welcome to Smart Study Planner")

    tasks = get_tasks()

    col1, col2 = st.columns(2)

    col1.metric("Total Study Tasks", len(tasks))
    col2.metric("AI Features", "3")

    st.subheader("Your Saved Tasks")

    if tasks:
        for task in tasks:
            st.write(
                f"📌 {task[1]} | Subject: {task[2]} | "
                f"Hours: {task[3]} | Deadline: {task[4]} days"
            )
    else:
        st.info("No tasks added yet. Start by adding a study task.")

elif page == "Add Study Tasks":
    st.header("Add a New Study Task")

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

        submitted = st.form_submit_button("Save Task")

        if submitted:
            try:
                result = add_study_task(
                    name, subject, hours, int(deadline)
                )
                st.success(result)
            except Exception as e:
                st.error(str(e))

elif page == "Study Planner":
    st.header("Generate Your Study Plan")

    available_days = st.number_input(
        "How many days are available?",
        min_value=1,
        value=7
    )

    max_hours = st.number_input(
        "Maximum study hours per day",
        min_value=1,
        max_value=10,
        value=4
    )

    if st.button("Generate Study Plan"):
        try:
            plan = create_study_plan(
                int(available_days), int(max_hours)
            )

            if plan:
                st.success("Study plan generated successfully!")

                for item in plan:
                    st.write(
                        f"📅 Day {item['day']}: "
                        f"{item['task']} — {item['hours']} hours"
                    )
            else:
                st.warning(
                    "No feasible study plan found. "
                    "Check your task deadlines and available hours."
                )
        except Exception as e:
            st.error(str(e))

elif page == "Ask AI":
    st.header("Ask Questions from Your Study Notes")

    uploaded_file = st.file_uploader(
        "Upload your PDF study material",
        type=["pdf"]
    )

    question = st.text_input(
        "Enter your question"
    )

    if st.button("Get Verified Answer"):
        if uploaded_file is None:
            st.warning("Please upload a PDF file first.")
        elif not question.strip():
            st.warning("Please enter a question.")
        else:
            try:
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=".pdf"
                ) as temp_file:
                    temp_file.write(uploaded_file.getvalue())
                    pdf_path = temp_file.name

                with st.spinner("Searching your study material..."):
                    result = answer_study_question(
                        pdf_path, question
                    )

                st.subheader("Answer")
                st.write(result["answer"])

                st.subheader("Sources")
                for source in result["sources"]:
                    st.write(
                        f"Page {source['page']} | "
                        f"Similarity: {source['similarity']:.3f}"
                    )

            except Exception as e:
                st.error(str(e))

            finally:
                if "pdf_path" in locals() and os.path.exists(pdf_path):
                    os.remove(pdf_path)

st.sidebar.markdown("---")
st.sidebar.caption("Smart Study Planner | AI Project")
