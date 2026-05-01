import streamlit as st
from ui.learning_page import show_learning_page
from ui.practice_page import show_practice
from ui.test_page import start_test
from ui.ai_tutor import ai_tutor
from ui.weak_topic_trainer import weak_topic_trainer
from ui.study_planner import study_planner
from ui.performance_dashboard import show_dashboard
from ui.mock_test import show_mock_test_page
from auth_ui import show_auth
from onboarding import onboarding
from db import users
import json
import os

# --- AUTH CHECK ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    show_auth()
    st.stop()

# --- WELCOME SCREEN STATE ---
if "show_welcome" not in st.session_state:
    st.session_state.show_welcome = False

# --- WELCOME SCREEN BLOCK ---
if st.session_state.show_welcome:
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0a1f44, #112d63) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="
        text-align: center;
        margin-top: 180px;
        color: #FFD700;
        font-size: 56px;
        font-weight: bold;
        letter-spacing: 2px;
        text-shadow: 0px 4px 15px rgba(255, 215, 0, 0.4);
    ">
        🏦 Welcome to ExamVault
    </div>
    <div style="
        text-align: center;
        color: #a8c8ff;
        font-size: 20px;
        margin-top: 16px;
    ">
        Your AI-powered Banking Exam Preparation Partner
    </div>
    """, unsafe_allow_html=True)

    # Audio autoplay via HTML
    audio_path = "welcome.mp3"
    if os.path.exists(audio_path):
        with open(audio_path, "rb") as f:
            audio_bytes = f.read()
        import base64
        audio_b64 = base64.b64encode(audio_bytes).decode()
        st.markdown(f"""
        <audio autoplay>
            <source src="data:audio/mp3;base64,{audio_b64}" type="audio/mp3">
        </audio>
        """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("🚀 Start Your Preparation", use_container_width=True):
            st.session_state.show_welcome = False
            st.session_state.nav = "subject"
            st.rerun()

    st.stop()

if not onboarding():
    st.stop()

# --- LOAD USER DATA ---
if "user_data" not in st.session_state:
    user = users.find_one({"name": st.session_state.user})

    # Migration Logic (Old to New Structure)
    if user and "exams" not in user:
        old_exam_data = {
            "exam": user.get("exam", "IBPS Clerk"),
            "stage": user.get("stage", "Prelims"),
            "days": user.get("days", 0)
        }
        users.update_one(
            {"_id": user["_id"]},
            {"$set": {"exams": [old_exam_data]}, "$unset": {"exam": "", "stage": "", "days": ""}}
        )
        user = users.find_one({"_id": user["_id"]})

    st.session_state.user_data = user

user_data = st.session_state.user_data

# --- SESSION DEFAULTS ---
# ✅ FIX: user DB-la exams array la irundhu first exam eduthu role & stage set pannanum
if "role" not in st.session_state or "stage" not in st.session_state:
    exams_list = user_data.get("exams", [])
    if exams_list:
        st.session_state.role  = exams_list[0].get("exam",  "IBPS Clerk")
        st.session_state.stage = exams_list[0].get("stage", "Prelims")
    else:
        # exams array illana fallback
        st.session_state.role  = user_data.get("role",  "IBPS Clerk")
        st.session_state.stage = user_data.get("stage", "Prelims")

if "nav" not in st.session_state:
    st.session_state.nav = "subject"

if "page" not in st.session_state:
    st.session_state.page = "learn"

if "history" not in st.session_state:
    st.session_state.history = []

# --- UI CONFIG ---
st.set_page_config(page_title="AI Banking Exam Tutor", page_icon="🏦", layout="wide")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0a1f44, #112d63); color: white; }
h1, h2, h3, h4, h5 { color: #ffffff; }
.card { background: linear-gradient(135deg, #e3f2fd, #bbdefb); color: #0a1f44; padding: 15px; border-radius: 12px; margin-bottom: 10px; box-shadow: 0px 6px 20px rgba(0,0,0,0.2); }
div.stButton > button { background: linear-gradient(135deg, #ffd60a, #ffea00); color: #0a1f44; border-radius: 10px; padding: 10px 16px; font-weight: bold; border: none; }
div.stButton > button:hover { background: linear-gradient(135deg, #ffea00, #ffd60a); transform: scale(1.05); }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #1aa6a6, #129191); width: 320px !important; }
[data-testid="stMetricLabel"] p { color: #ffffff !important; font-weight: bold !important; }
.stTabs [data-baseweb="tab"] p { color: #ffffff !important; }
.stTabs [aria-selected="true"] p { color: #0a1f44 !important; }
</style>
""", unsafe_allow_html=True)

# --- LOAD DATA ---
with open("data/exam_structure.json") as f:
    exam_structure = json.load(f)

with open("data/exam_pattern.json") as f:
    exam_pattern = json.load(f)

# --- HEADER ---
col1, col2, col3, col4 = st.columns([1, 7, 1, 1])
with col1:
    if len(st.session_state.history) > 0:
        if st.button("⬅"):
            prev = st.session_state.history.pop()
            st.session_state.nav, st.session_state.page = prev["nav"], prev["page"]
            st.rerun()
with col2:
    st.title("🏦 AI Banking Exam Learning Assistant")
with col3:
    if st.button("🚪"): st.session_state.clear(); st.rerun()
with col4:
    if st.button("👤"): st.session_state.nav = "profile"; st.rerun()

# --- PROFILE PAGE ---
if st.session_state.nav == "profile":
    user = users.find_one({"name": st.session_state.user})
    st.session_state.user_data = user
    st.markdown("## 👤 My Learning Hub")
    ca, cb, ce = st.columns(3)
    ca.metric("👤 Name", user.get("name", "—"))
    cb.metric("🎓 Qualification", user.get("qualification", "—"))
    ce.metric("🎯 Interest", user.get("interest", "—"))

    tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "🎯 Weak Topics", "📅 Study Planner", "👤 Profile & Exams"])
    with tab1: show_dashboard()
    with tab2: weak_topic_trainer()
    with tab3: study_planner()
    with tab4:
        st.markdown("### 📘 My Exams")
        for idx, e in enumerate(user.get("exams", [])):
            c1, c2 = st.columns([3, 1])
            with c1: st.write(f"**{e['exam']}** - {e['stage']} | 📅 {e['days']} Days Left {'🟢' if st.session_state.role == e['exam'] else ''}")
            with c2:
                if st.button("Switch", key=f"sw_{idx}"):
                    st.session_state.role  = e['exam']
                    st.session_state.stage = e['stage']
                    st.rerun()
    if st.button("⬅ Back to Exam"): st.session_state.nav = "subject"; st.rerun()
    st.stop()

# --- SUBTOPICS DICT ---
subtopics = {
    "Quantitative Aptitude": ["Simplification","Number Series","Quadratic Equation",
"Data Interpretation","Quantity Comparison","Data Sufficiency",
"Permutation & Combination","Probability","Percentage","Profit & Loss",
"Simple Interest","Compound Interest","Ratio & Proportion","Partnership",
"Average","Age Problems","Time & Work","Pipes & Cistern",
"Time Speed Distance","Boat & Stream","Mixture & Alligation"],
    "Reasoning": ["Puzzle","Seating Arrangement","Syllogism","Inequality","Blood Relation",
"Direction Sense","Order & Ranking","Coding Decoding","Alphanumeric Series",
"Input Output","Data Sufficiency","Miscellaneous"],
    "English": ["Reading Comprehension","Cloze Test","Fill in the Blanks","Error Detection",
"Sentence Improvement","Para Jumbles","Sentence Connector",
"Phrase Replacement","Word Swap","Synonyms & Antonyms","Idioms & Phrases"],
    "General Awareness": ["Banking Current Affairs","Economy News","Government Schemes","RBI Updates",
"Budget","Banking Mergers","Static GK","Important Days","Awards",
"Books & Authors","Sports"],
    "Banking Awareness": ["RBI Functions","Monetary Policy","Types of Bank","Banking Terms","NPA","Basel Norms",
"Financial Institutions","NEFT","RTGS","UPI"],
    "Computer Awareness": ["Computer Fundamentals","Hardware","Software","Operating System","MS Office","Internet","Networking",
"Database","Cyber Security","Abbreviations"],
    "Economic & Social Issues": ["Indian Economy","Poverty","Unemployment","Inflation","Fiscal Policy","Monetary Policy",
"Sustainable Development","Social Structure","Globalization"],
    "Agriculture & Rural Development (ARD)": ["Agriculture Basics","Soil","Cropping Pattern","Irrigation","Animal Husbandry",
"Forestry","Rural Development Schemes","Agriculture Economics"],
    "Finance & Management": ["Financial System","Financial Markets","Risk Management","Derivatives","Financial Institutions",
"Management Theories","Leadership","Motivation","Communication","HR Management"],
    "Insurance Awareness": ["Insurance Principles","Types of Insurance","Life Insurance","General Insurance",
"IRDAI","Insurance Terms","Insurance Products"],
    "Data Analysis & Data Interpretation": ["Data Interpretation"]
}

# --- NAVIGATION LOGIC ---
if st.session_state.nav == "subject":
    role, stage = st.session_state.role, st.session_state.stage
    st.markdown(f"## 📚 {role} — {stage}")
    col1, col2 = st.columns([3, 1])
    with col1:
        p = exam_pattern[role][stage]
        st.markdown(f"**Questions:** {p['questions']} | **Marks:** {p['marks']} | **Time:** {p['time']}")
        for sec, val in p["sections"].items(): st.write(f"• {sec}: {val}")
    with col2:
        if st.button("Start Mock Test", use_container_width=True):
            st.session_state.history.append({"nav": st.session_state.nav, "page": st.session_state.page})
            st.session_state.nav = "mock"; st.rerun()
    st.markdown("---")
    subjects = exam_structure[role][stage]
    cols = st.columns(2)
    for i, sub in enumerate(subjects):
        with cols[i % 2]:
            if st.button(sub, use_container_width=True):
                st.session_state.history.append({"nav": st.session_state.nav, "page": st.session_state.page})
                st.session_state.topic = sub; st.session_state.nav = "subtopic"; st.rerun()

elif st.session_state.nav == "subtopic":
    topic = st.session_state.topic
    progress = user_data.get("progress", {}).get(topic, {})
    unlocked_level = progress.get("difficulty_unlocked", "Easy")

    st.markdown(f"## {topic}")
    if "difficulty" not in st.session_state: st.session_state.difficulty = None

    if st.session_state.difficulty is None:
        st.markdown("### Select Difficulty")
        c1, c2, c3 = st.columns(3)

        if c1.button("🟢 Easy", use_container_width=True): st.session_state.difficulty = "Easy"; st.rerun()

        is_mod_locked = unlocked_level not in ["Moderate", "Advanced"]
        mod_label = "🟡 Moderate 🔒" if is_mod_locked else "🟡 Moderate"
        if c2.button(mod_label, use_container_width=True, disabled=is_mod_locked):
            st.session_state.difficulty = "Moderate"; st.rerun()

        is_adv_locked = unlocked_level != "Advanced"
        adv_label = "🔴 Advanced 🔒" if is_adv_locked else "🔴 Advanced"
        if c3.button(adv_label, use_container_width=True, disabled=is_adv_locked):
            st.session_state.difficulty = "Advanced"; st.rerun()
    else:
        st.markdown(f"### {st.session_state.difficulty} Level")
        completed = progress.get("completed_subtopics", [])

        cols = st.columns(2)
        for i, sub in enumerate(subtopics[topic]):
            with cols[i % 2]:
                is_locked = i > 0 and subtopics[topic][i-1] not in completed
                label = f"{sub} 🔒" if is_locked else sub

                if st.button(label, use_container_width=True, disabled=is_locked):
                    st.session_state.history.append({"nav": st.session_state.nav, "page": st.session_state.page})
                    st.session_state.subtopic = sub; st.session_state.nav = "learning"; st.session_state.page = "learn"; st.rerun()

        st.markdown("---")
        if st.button("➡ Go to Sectional Test", use_container_width=True):
            st.session_state.history.append({"nav": st.session_state.nav, "page": st.session_state.page})
            st.session_state.nav = "section"; st.rerun()
        if st.button("⬅ Change Difficulty"): st.session_state.difficulty = None; st.rerun()

elif st.session_state.nav == "section":
    start_test(st.session_state.get("topic"))

elif st.session_state.nav == "mock":
    show_mock_test_page()

elif st.session_state.nav == "learning":
    topic, subtopic = st.session_state.topic, st.session_state.subtopic
    st.markdown(f"### {topic} → {subtopic}")
    if st.session_state.page == "learn":
        show_learning_page(topic, subtopic)
        if st.button("➡ Go to Practice"):
            st.session_state.history.append({"nav": st.session_state.nav, "page": st.session_state.page})
            st.session_state.page = "practice"; st.rerun()
    elif st.session_state.page == "practice":
        show_practice(topic, subtopic)
    elif st.session_state.page == "analysis": show_dashboard()
    elif st.session_state.page == "weak": weak_topic_trainer()
    elif st.session_state.page == "planner": study_planner()
    ai_tutor()

# --- SIDEBAR ---
st.sidebar.markdown("---")
if st.sidebar.button("👤 My Learning Hub", use_container_width=True):
    st.session_state.nav = "profile"; st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("## Previous Year Papers")
papers_folder = "previous_papers"
if os.path.exists(papers_folder):
    search = st.sidebar.text_input("Search Papers")
    for file in sorted(os.listdir(papers_folder)):
        if search.lower() in file.lower():
            with open(os.path.join(papers_folder, file), "rb") as f:
                st.sidebar.download_button(label=file, data=f, file_name=file)