import streamlit as st
import json, random, time
from rag.rag_engine import BankingRAG
from db import users

API_KEY = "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"
rag = BankingRAG(API_KEY)

def load_topic_questions(topic):
    with open("data/dataset.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return [q for q in data if q.get("topic") == topic and q["question"] not in st.session_state.get("used_questions", set())]

def start_test(topic):
    if "test_topic" not in st.session_state or st.session_state.test_topic != topic:
        st.session_state.test_topic = topic
        for k in ["test_questions","test_index","answers","time_taken","q_start_time","review_index"]:
            if k in st.session_state: del st.session_state[k]
        st.session_state.used_questions = set()

    st.markdown("## Sectional Test")
    questions = load_topic_questions(topic)
    
    # AI Question Generation if data is less than 20
    if len(questions) < 20:
        ai_text = rag.generate_pattern_questions(topic, 20-len(questions))
        if ai_text: questions.extend(rag.parse_multiple_questions(ai_text))
        while len(questions) < 20: questions.append(random.choice(questions))

    if "test_questions" not in st.session_state:
        st.session_state.test_questions = random.sample(questions, 20)
        st.session_state.test_index = 0
        st.session_state.answers = {}
        st.session_state.time_taken = {}
        st.session_state.q_start_time = time.time()

    qset = st.session_state.test_questions
    index = st.session_state.test_index
    test_finished = index >= 20

    # PALETTE (Unchanged)
    cols = st.columns(20)
    for i in range(20):
        label = str(i + 1)
        bg = "white"
        if test_finished:
            ua = st.session_state.answers.get(i)
            bg = "#b6f7b6" if ua == qset[i]["answer"] else "#ffb3b3" if ua else "white"
        elif i == index: bg = "lightgrey"
        elif i in st.session_state.answers: bg = "yellow"
        cols[i].markdown(f"<div style='background:{bg};padding:5px;text-align:center;border-radius:4px;color:black'>{label}</div>", unsafe_allow_html=True)

    st.markdown("---")

    if test_finished:
        st.success("Test Completed")
        correct = sum(1 for i, q in enumerate(qset) if st.session_state.answers.get(i) == q["answer"])
        st.write(f"### Result: {correct}/20")

        # 🔥 DIFFICULTY UNLOCK LOGIC
        if correct >= 15:
            st.balloons()
            st.success("🏆 Goal Reached! Next difficulty level unlocked in this topic.")
            users.update_one({"name": st.session_state.user_data["name"]}, {"$set": {f"progress.{topic}.difficulty_unlocked": "Moderate"}})
        else:
            st.warning("Score 15+ to unlock next difficulty level.")

        # [REMAINING REVIEW LOGIC AS PER YOUR ORIGINAL CODE]
        if st.button("See AI Explanation"):
            q = qset[st.session_state.get("review_index", 0)]
            st.info(rag.tutor(f"Explain: {q['question']} Answer: {q['answer']}"))
        return

    # QUESTION UI (Unchanged)
    q = qset[index]
    st.markdown(f"### Q{index + 1}"); st.write(q["question"])
    ans = st.radio("Choose", list(q["options"].keys()), format_func=lambda x: f"{x}. {q['options'][x]}", index=None, key=f"tq_{index}")
    
    elapsed = time.time() - st.session_state.q_start_time
    st.info(f"Time: {int(elapsed)}s")

    c1, c2, c3 = st.columns(3)
    if c1.button("Previous") and index > 0: st.session_state.test_index -= 1; st.rerun()
    if c2.button("Next"):
        if ans: st.session_state.answers[index] = ans
        st.session_state.test_index += 1; st.session_state.q_start_time = time.time(); st.rerun()
    if c3.button("Submit"): st.session_state.test_index = 20; st.rerun()