import streamlit as st
from utils.progress_tracker import get_weak_topics
from rag.rag_engine import BankingRAG

API_KEY = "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"

rag = BankingRAG(API_KEY)


def weak_topic_trainer():

    # STEP 4 — use session_state.user_data
    user = st.session_state.user_data

    exam = user.get("exam")
    interest = user.get("interest")

    st.markdown("## 🎯 Weak Topic Trainer")

    st.write(f"📘 Exam: {exam}")
    st.write(f"🎯 Interest: {interest}")

    weak_topics = get_weak_topics()

    # No weak topics
    if len(weak_topics) == 0:
        st.success("Great! No weak topics detected yet.")
        return

    st.warning(
        f"You seem weak in: {', '.join(weak_topics)}"
    )

    if st.button("Practice Weak Topics"):

        topic = weak_topics[0]

        # STEP 4 — Personalized prompt using user data
        prompt = f"""
Generate 5 banking exam level MCQ questions for {exam} exam
from topic: {topic}

User interest area: {interest}

Format:

Question:
A)
B)
C)
D)
Answer:
"""

        questions = rag.tutor(prompt)

        st.write(questions)