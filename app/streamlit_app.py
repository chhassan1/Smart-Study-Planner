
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
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================
# CUSTOM WEBSITE DESIGN
# =========================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

[data-testid="stAppViewContainer"] {
    background: #f5f7fc;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

[data-testid="stSidebar"] {
    background: #111827;
}

[data-testid="stSidebar"] * {
    color: #f9fafb !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 9px 12px;
    border-radius: 9px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #263449;
}

.hero {
    background: linear-gradient(120deg, #172554, #4338ca, #6d28d9);
    padding: 32px;
    border-radius: 20px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 32px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #e0e7ff;
    font-size: 15px;
}

.section-heading {
    color: #172554;
    font-size: 23px;
    font-weight: 750;
    margin-top: 25px;
    margin-bottom: 15px;
}

[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 4px 15px rgba(15, 23, 42, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748b !important;
}

[data-testid="stMetricValue"] {
    color: #172554 !important;
    font-weight: 800;
}

[data-testid="stMetric"] * {
    color: #172554 !important;
}

[data-testid="stButton"] button,
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(100deg, #4338ca, #6d28d9);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 11px 18px;
    font-weight: 650;
    transition: 0.2s;
}

[data-testid="stButton"] button:hover,
[data-testid="stFormSubmitButton"] button:hover {
    background: #312e81;
    border: none;
    color: white !important;
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    border-radius: 10px;
    background: white;
}

[data-testid="stFileUploader"] {
    background: white;
    border: 2px dashed #a5b4fc;
    border-radius: 15px;
    padding: 15px;
}

.answer-box {
    background: #eef2ff;
    border: 1px solid #c7d2fe;
    border-left: 5px solid #4f46e5;
    padding: 22px;
    border-radius: 12px;
    color: #172554;
    line-height: 1.8;
}

.footer {
    text-align: center;
    color: #94a3b8;
    font-size: 12px;
    padding: 30px 0 5px 0;
}



    

/* Premium lavender input fields only */
.main [data-testid="stTextInput"] input,
.main [data-testid="stNumberInput"] input,
.main [data-testid="stTextArea"] textarea,
.main [data-testid="stDateInput"] input {
    background: #E8EAFE !important;
    color: #1E1B4B !important;
    -webkit-text-fill-color: #1E1B4B !important;
    caret-color: #4338CA !important;
    border: 1px solid #A5B4FC !important;
    border-radius: 10px !important;
}

/* Dropdown background */
.main [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #E8EAFE !important;
    color: #1E1B4B !important;
    border-color: #A5B4FC !important;
}

/* Placeholder */
.main input::placeholder,
.main textarea::placeholder {
    color: #6366A1 !important;
    -webkit-text-fill-color: #6366A1 !important;
    opacity: 1 !important;
}

/* Focus effect */
.main [data-testid="stTextInput"] input:focus,
.main [data-testid="stNumberInput"] input:focus,
.main [data-testid="stTextArea"] textarea:focus {
    border: 1px solid #6366F1 !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.18) !important;
}

/* Number input controls */
.main [data-testid="stNumberInput"] button {
    background: #DDE2FF !important;
    color: #3730A3 !important;
}


/* FORCE BLACK TEXT IN ALL INPUT FIELDS */
.main input,
.main textarea,
.main select,
.main [data-baseweb="select"] *,
.main [data-baseweb="input"] *,
.main [data-baseweb="textarea"] * {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    caret-color: #000000 !important;
}

/* Chrome autofill text */
.main input:-webkit-autofill,
.main input:-webkit-autofill:hover,
.main input:-webkit-autofill:focus {
    -webkit-text-fill-color: #000000 !important;
}

/* Input backgrounds */
.main input,
.main textarea {
    background-color: #E8EAFE !important;
}


/* FINAL INPUT TEXT COLOUR FIX */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input,
[data-baseweb="input"] input,
[data-baseweb="textarea"] textarea {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    caret-color: #000000 !important;
    background-color: #E8EAFE !important;
}

/* Dropdown text */
[data-testid="stSelectbox"] [data-baseweb="select"] * {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

/* File uploader text */
[data-testid="stFileUploader"] {
    color: #000000 !important;
}

</style>
""", unsafe_allow_html=True)


# =========================
# SIDEBAR
# =========================

st.sidebar.markdown("""
<div style="padding:12px 0 20px 0;">
    <div style="font-size:32px;">📚</div>
    <h2 style="margin:5px 0;">Study Planner</h2>
    <p style="color:#9ca3af !important;font-size:12px;">
        Your AI Learning Companion
    </p>
</div>
""", unsafe_allow_html=True)

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Add Study Tasks",
        "Study Planner",
        "Ask AI"
    ]
)

st.sidebar.markdown("---")

st.sidebar.markdown("""
<div style="
background:#1f2937;
padding:16px;
border-radius:12px;
">
<b>✨ Study Smarter</b>
<p style="font-size:12px;color:#cbd5e1 !important;">
Organize your studies, manage your time and learn with AI.
</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.caption("Smart Study Planner | BS AI Project")


# =========================
# DASHBOARD
# =========================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Welcome to Your Study Space 👋</h1>
        <p>Your personal assistant for smarter learning and better productivity.</p>
    </div>
    """, unsafe_allow_html=True)

    tasks = get_tasks()

    total_tasks = len(tasks)
    total_hours = sum(float(task[3]) for task in tasks)

    st.markdown(
        '<div class="section-heading">Your Study Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("📌 Total Tasks", total_tasks)
    col2.metric("⏱️ Study Hours", f"{total_hours:g}")
    col3.metric("🤖 AI Features", "3")

    st.markdown(
        '<div class="section-heading">Your Saved Tasks</div>',
        unsafe_allow_html=True
    )

    if tasks:

        for task in tasks:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                col1.markdown(f"**📖 {task[1]}**")
                col1.caption(f"Subject: {task[2]}")

                col2.markdown(f"**⏱️ {task[3]} hours**")
                col2.caption(f"Deadline: {task[4]} days")

    else:

        st.info(
            "No tasks added yet. Visit Add Study Tasks to get started."
        )


# =========================
# ADD STUDY TASKS
# =========================

elif page == "Add Study Tasks":

    st.markdown("""
    <div class="hero">
        <h1>📝 Manage Your Studies</h1>
        <p>Add assignments and organize your learning activities.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Create a New Study Task")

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
            "➕ Save Study Task",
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
        <h1>📅 Your Smart Study Planner</h1>
        <p>Create a study schedule based on your available time and deadlines.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Customize Your Study Schedule")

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

    if st.button(
        "✨ Generate My Study Plan",
        use_container_width=True
    ):

        try:

            plan = create_study_plan(
                int(available_days),
                int(max_hours)
            )

            if plan:

                st.success("Your study plan is ready!")

                for item in plan:

                    with st.container(border=True):

                        st.markdown(
                            f"### 📅 Day {item['day']}"
                        )

                        st.write(
                            f"**📖 Task:** {item['task']}"
                        )

                        st.write(
                            f"**⏱️ Study Time:** {item['hours']} hours"
                        )

            else:

                st.warning(
                    "No feasible study plan found. "
                    "Check your deadlines and available hours."
                )

        except Exception as e:
            st.error(str(e))


# =========================
# ASK AI
# =========================

elif page == "Ask AI":

    st.markdown("""
    <div class="hero">
        <h1>🤖 Your AI Study Assistant</h1>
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

st.markdown("""
<div class="footer">
    Made with ❤️ | Smart Study Planner | AI-Powered Learning
</div>
""", unsafe_allow_html=True)
