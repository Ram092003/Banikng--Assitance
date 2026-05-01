import streamlit as st
import json
import random
import time
from rag.rag_engine import BankingRAG
from db import users

API_KEY = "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"
rag = BankingRAG(API_KEY)

def load_questions():
    with open("data/dataset.json","r",encoding="utf-8") as f:
        return json.load(f)

def get_subtopic_questions(data, subtopic):
    return [q for q in data if q.get("sub_topic") == subtopic]

def show_practice(topic, subtopic):
    data = load_questions()
    qs = get_subtopic_questions(data, subtopic)
    st.markdown(f"## 🧪 Practice → {topic} → {subtopic}")

    if len(qs) == 0:
        st.warning("No questions found for this subtopic")
        return

    if "practice_page" not in st.session_state:
        st.session_state.practice_page = "menu"

    # --- MENU SECTION ---
    if st.session_state.practice_page == "menu":
        st.markdown("### 🔹 Pattern Practice")
        cols = st.columns(5)
        for i in range(5):
            if cols[i].button(f"Pattern {i+1}"):
                st.session_state.practice_page = f"pattern_{i}"
                st.rerun()

        st.markdown("---")
        st.markdown("### 🔹 Set Test (Progress: ≥75 to Unlock)")

        if "completed_sets" not in st.session_state:
            st.session_state.completed_sets = {}
        if subtopic not in st.session_state.completed_sets:
            st.session_state.completed_sets[subtopic] = []

        cols = st.columns(5)
        for i in range(5):
            # LOCK LOGIC: Next set unlocks only if previous set is in completed_sets
            if i > 0 and (i-1) not in st.session_state.completed_sets[subtopic]:
                cols[i].button(f"Set {i+1} 🔒", disabled=True)
                continue

            if cols[i].button(f"Set {i+1}"):
                for k in ["qset","index","answers","review_mode","review_index"]:
                    if k in st.session_state: del st.session_state[k]
                st.session_state.practice_page = f"set_{i}"
                st.session_state.qset = random.sample(qs, min(20,len(qs)))
                st.session_state.index = 0
                st.session_state.answers = {}
                st.session_state.start_time = time.time()
                st.session_state.review_mode = False
                st.session_state.review_index = 0
                st.session_state.current_set = i
                st.rerun()
        return

    # --- PATTERN PAGE (Unchanged as per your request) ---
    if "pattern_" in st.session_state.practice_page:
        st.markdown(f"## 📘 {st.session_state.practice_page.upper()}")
        q = random.choice(qs)
        st.write(q["question"])
        options = q["options"]
        ans = st.radio("Choose", list(options.keys()), format_func=lambda x: f"{x}. {options[x]}", index=None, key="pattern_q")
        if ans:
            bg = '#b6f7b6' if ans == q["answer"] else '#ffb3b3'
            st.markdown(f"<div style='background:{bg};padding:8px'>{ans}. {options[ans]}</div>", unsafe_allow_html=True)
            with st.spinner("AI explaining..."):
                st.info(rag.tutor(f"Explain step by step: Question: {q['question']} Options: {q['options']} Answer: {q['answer']}"))
        if st.button("⬅ Back"):
            st.session_state.practice_page = "menu"; st.rerun()
        return

    # --- SET TEST PAGE (Score Logic Added) ---
    if "set_" in st.session_state.practice_page:
        qset = st.session_state.qset
        
        # REVIEW MODE
        if st.session_state.review_mode:
            r = st.session_state.review_index
            q = qset[r]
            st.markdown(f"## 🔍 Review Question {r+1}")
            st.write(q["question"])
            user_ans = st.session_state.answers.get(r)
            for opt, text in q["options"].items():
                if opt == q["answer"]: st.markdown(f"<div style='background:#b6f7b6'>{opt}. {text}</div>", unsafe_allow_html=True)
                elif opt == user_ans: st.markdown(f"<div style='background:#ffb3b3'>{opt}. {text}</div>", unsafe_allow_html=True)
                else: st.write(f"{opt}. {text}")
            if st.button("🧠 Explain"): st.info(rag.tutor(f"Explain: {q['question']}"))
            if st.button("⬅ Practice Page"):
                st.session_state.practice_page = "menu"
                for k in ["qset","index","answers","review_mode","review_index"]:
                    if k in st.session_state: del st.session_state[k]
                st.rerun()
            c1, c2 = st.columns(2)
            if c1.button("⬅ Previous") and r > 0: st.session_state.review_index -= 1; st.rerun()
            if c2.button("Next ➡") and r < len(qset)-1: st.session_state.review_index += 1; st.rerun()
            return

        # TEST MODE
        index = st.session_state.index
        if index >= len(qset):
            st.markdown("## 📊 Result")
            correct = sum(1 for i,q in enumerate(qset) if st.session_state.answers.get(i) == q["answer"])
            score = (correct / len(qset)) * 100
            st.metric("Score", f"{score}%", delta="Target: 75%")

            # 🔥 UNLOCK NEXT SUBTOPIC/SET LOGIC
            if score >= 75:
                st.success("✅ Set Mastered! Next set/subtopic unlocked.")
                current_set = st.session_state.current_set
                if current_set not in st.session_state.completed_sets[subtopic]:
                    st.session_state.completed_sets[subtopic].append(current_set)
                # DB Sync for unlocking next subtopic
                users.update_one({"name": st.session_state.user_data["name"]}, {"$addToSet": {f"progress.{topic}.completed_subtopics": subtopic}})
            else:
                st.error("❌ Score < 75%. You must re-attempt to unlock progression.")

            col1, col2 = st.columns(2)
            if col1.button("🔁 Retake"): st.session_state.practice_page = "menu"; st.rerun()
            if col2.button("⬅ Back to Menu"):
                st.session_state.practice_page = "menu"
                for k in ["qset","index","answers","review_mode","review_index"]:
                    if k in st.session_state: del st.session_state[k]
                st.rerun()
            if st.button("🔍 Review Answers"): st.session_state.review_mode = True; st.rerun()
            return

        # QUESTION DISPLAY
        q = qset[index]
        st.markdown(f"### Q{index+1}")
        st.write(q["question"])
        ans = st.radio("Choose", list(q["options"].keys()), format_func=lambda x: f"{x}. {q['options'][x]}", index=None, key=f"test_{index}")
        if ans:
            st.session_state.answers[index] = ans
            st.session_state.index += 1; st.rerun()

        c1, c2, c3 = st.columns(3)
        if c1.button("Previous") and index > 0: st.session_state.index -= 1; st.rerun()
        if c2.button("Next"): st.session_state.index += 1; st.rerun()
        if c3.button("Submit"): st.session_state.index = len(qset); st.rerun()