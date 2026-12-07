import json
import streamlit as st
from backend.database import initialize_database, save_interview, get_recent_interviews
from backend.interview_service import generate_questions, evaluate_answers

st.set_page_config(page_title="AI Virtual Interviewer", page_icon="🎙️", layout="wide")
initialize_database()

st.title("🎙️ AI-Powered Virtual Interviewer")
st.caption("Practice interviews, receive structured feedback, and improve with every attempt.")

with st.sidebar:
    st.header("Interview setup")
    role = st.selectbox(
        "Choose your target role",
        ["Python Developer", "Java Developer", "Data Analyst",
         "AI/ML Engineer", "Frontend Developer", "Software Engineer", "Other"],
    )
    if role == "Other":
        role = st.text_input("Enter your target role", placeholder="e.g. Backend Developer")
    interview_type = st.selectbox(
        "Interview type", ["Technical", "HR", "Behavioral", "Mixed"]
    )
    question_count = st.slider("Number of questions", 3, 10, 5)
    start = st.button("Generate interview", type="primary", use_container_width=True)

if start:
    if not role or not role.strip():
        st.warning("Please enter a target role.")
    else:
        with st.spinner("Gemini is preparing your interview questions..."):
            try:
                st.session_state.questions = generate_questions(
                    role, interview_type, question_count
                )
                st.session_state.role = role
                st.session_state.interview_type = interview_type
                st.session_state.answers = [""] * len(st.session_state.questions)
                st.session_state.evaluation = None
            except Exception as exc:
                st.error(str(exc))

if "questions" in st.session_state:
    st.subheader(f"Your {st.session_state.interview_type} interview")
    st.write(f"**Target role:** {st.session_state.role}")
    with st.form("answer_form"):
        answers = []
        for index, question in enumerate(st.session_state.questions):
            st.markdown(f"**Question {index + 1}.** {question}")
            answer = st.text_area(
                "Your answer",
                key=f"answer_{index}",
                height=110,
                placeholder="Write your answer here...",
            )
            answers.append(answer)
        submitted = st.form_submit_button("Submit answers for AI evaluation", type="primary")

    if submitted:
        if any(not answer.strip() for answer in answers):
            st.warning("Please answer every question before submitting.")
        else:
            with st.spinner("Gemini is evaluating your answers..."):
                try:
                    result = evaluate_answers(
                        st.session_state.role,
                        st.session_state.interview_type,
                        st.session_state.questions,
                        answers,
                    )
                    st.session_state.evaluation = result
                    save_interview(
                        st.session_state.role,
                        st.session_state.interview_type,
                        json.dumps(st.session_state.questions),
                        json.dumps(answers),
                        json.dumps(result),
                    )
                except Exception as exc:
                    st.error(str(exc))

if st.session_state.get("evaluation"):
    result = st.session_state.evaluation
    st.divider()
    st.subheader("Your interview report")
    score = result.get("overall_score", "N/A")
    st.metric("Overall score", f"{score}/10" if isinstance(score, (int, float)) else score)
    st.write(result.get("summary", ""))
    left, right = st.columns(2)
    with left:
        st.markdown("### Strengths")
        for item in result.get("strengths", []):
            st.success(item)
    with right:
        st.markdown("### Areas to improve")
        for item in result.get("improvements", []):
            st.info(item)
    st.markdown("### Question-wise feedback")
    for item in result.get("answer_feedback", []):
        with st.expander(item.get("question", "Answer feedback")):
            st.write(f"**Score:** {item.get('score', 'N/A')}/10")
            st.write(item.get("feedback", ""))
            st.write("**How to improve:**", item.get("sample_improvement", ""))

st.divider()
st.subheader("Recent interview history")
history = get_recent_interviews()
if history:
    for item in history:
        st.write(
            f"**{item['role']}** · {item['interview_type']} · "
            f"{item['created_at']}"
        )
else:
    st.caption("Your completed interviews will appear here.")
