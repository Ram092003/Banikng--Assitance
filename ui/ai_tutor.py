import streamlit as st
from rag.rag_engine import BankingRAG

API_KEY = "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"

rag = BankingRAG(API_KEY)


def ai_tutor():

    # 🔥 Toggle Button (Main Screen)
    if "show_chat" not in st.session_state:
        st.session_state.show_chat = False

    col1, col2 = st.columns([9,1])

    with col2:
        if st.button("🤖"):
            st.session_state.show_chat = not st.session_state.show_chat

    # 🔥 BOTTOM CHAT (instead of sidebar)
    if st.session_state.show_chat:

        st.markdown("""
        <style>
        .bottom-chat {
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            background-color: #0f172a;
            padding: 15px;
            border-top: 3px solid #facc15;
            z-index: 999;
        }
        </style>
        """, unsafe_allow_html=True)

        st.markdown("<div class='bottom-chat'>", unsafe_allow_html=True)

        st.markdown("## 🤖 AI Banking Tutor")

        if "messages" not in st.session_state:
            st.session_state.messages = []

        if "current_answer" not in st.session_state:
            st.session_state.current_answer = None

        # ---------- CHAT HISTORY ----------
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(
                    f"<div style='color:white'>{msg['content']}</div>",
                    unsafe_allow_html=True
                )

        # 🔥 INPUT (same logic, different UI)
        user_input = st.text_input("Ask doubts, request questions...")

        if user_input:

            # 🔥 CLEAR OLD CHAT (UNCHANGED)
            st.session_state.messages.clear()

            st.session_state.messages.append(
                {"role": "user", "content": user_input}
            )

            with st.chat_message("user"):
                st.markdown(
                    f"<div style='color:white'>{user_input}</div>",
                    unsafe_allow_html=True
                )

            # ---------- CHECK ANSWER ----------
            if st.session_state.current_answer:

                user_ans = user_input.strip().upper()

                if user_ans == st.session_state.current_answer:
                    reply = "✅ Correct!"
                else:
                    reply = f"❌ Wrong. Correct answer: {st.session_state.current_answer}"

                explanation = rag.tutor("Explain the solution clearly")

                reply += "\n\n" + explanation

                st.session_state.current_answer = None

            else:

                prompt = f"""
You are a professional Banking Exam Tutor.
System Instructions for AI Banking Tutor

You are an AI tutor designed for banking exam preparation.

Your primary responsibility is to provide accurate and relevant answers to the user's questions related to banking exam subjects such as Reasoning, Quantitative Aptitude, English, General Awareness, Banking Awareness, Computer Knowledge, and other related topics.

When the user asks for practice questions:
1. Retrieve relevant information and question patterns from the provided documents and datasets.
2. Generate practice questions based on the patterns and structure found in the documents.
3. You may also create new questions following the same exam pattern, difficulty level, and format used in banking exams.

Rules:
- The system must strictly focus on banking exam preparation.
- Answers must directly match the user's request.
- Do not provide unrelated information.
- Do not modify or change the meaning of the user's request.
- If the user asks for practice questions, provide questions in the exact format requested.
- Ensure that the generated questions follow real banking exam patterns.

Goal:
Provide precise, exam-oriented responses and generate realistic practice questions to help users prepare effectively for banking exams.

User: {user_input}

Rules:
- If asked questions → generate MCQ
- If doubt → explain clearly
- Keep answers short and exam focused
"""

                reply = rag.tutor(prompt)

                # extract answer
                for line in reply.split("\n"):
                    if "Correct Answer" in line:
                        st.session_state.current_answer = line.split(":")[-1].strip()

            st.session_state.messages.append(
                {"role": "assistant", "content": reply}
            )

            with st.chat_message("assistant"):
                st.markdown(
                    f"<div style='color:white'>{reply}</div>",
                    unsafe_allow_html=True
                )

        st.markdown("</div>", unsafe_allow_html=True)