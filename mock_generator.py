"""
mock_generator.py
Loads questions from mock_data.json (no MongoDB needed).
mock_data.json → project root la veiyyu.
"""

import json
import random
import os
from datetime import datetime

# ── Dataset Path ───────────────────────────────────────────────────
MOCK_DATA_PATH = os.path.join(os.path.dirname(__file__), "mock_data.json")


# ── Exam Config ────────────────────────────────────────────────────
EXAM_PATTERNS = {
    "IBPS Clerk": {"Reasoning": 35, "Quantitative Aptitude": 35, "English": 30},
    "IBPS PO":    {"Reasoning": 35, "Quantitative Aptitude": 35, "English": 30},
    "SBI Clerk":  {"Reasoning": 35, "Quantitative Aptitude": 35, "English": 30},
    "SBI PO":     {"Reasoning": 40, "Quantitative Aptitude": 40, "English": 30},
    "RRB PO":     {"Reasoning": 40, "Quantitative Aptitude": 40},
    "RRB Clerk":  {"Reasoning": 40, "Quantitative Aptitude": 40},
}

EXAM_DURATION = {
    "IBPS Clerk": 60, "IBPS PO": 60,
    "SBI Clerk":  60, "SBI PO":  60,
    "RRB PO":     45, "RRB Clerk": 45,
}

NEGATIVE_MARKING = {
    "IBPS Clerk": 0.25, "IBPS PO": 0.25,
    "SBI Clerk":  0.25, "SBI PO":  0.25,
    "RRB PO":     0.25, "RRB Clerk": 0.25,
}

CUTOFFS = {
    "IBPS Clerk": {"General": 60, "OBC": 55, "SC": 50, "ST": 45},
    "IBPS PO":    {"General": 55, "OBC": 50, "SC": 45, "ST": 40},
    "SBI Clerk":  {"General": 65, "OBC": 60, "SC": 55, "ST": 50},
    "SBI PO":     {"General": 60, "OBC": 55, "SC": 50, "ST": 45},
    "RRB PO":     {"General": 55, "OBC": 50, "SC": 45, "ST": 40},
    "RRB Clerk":  {"General": 50, "OBC": 45, "SC": 40, "ST": 35},
}


# ── Helpers ────────────────────────────────────────────────────────
def get_exam_pattern(exam_name):
    return EXAM_PATTERNS.get(exam_name, {"Reasoning": 35, "Quantitative Aptitude": 35, "English": 30})

def get_exam_duration(exam_name):
    return EXAM_DURATION.get(exam_name, 60) * 60

def get_negative_marking(exam_name):
    return NEGATIVE_MARKING.get(exam_name, 0.25)


# ── Load Dataset ───────────────────────────────────────────────────
def load_mock_dataset():
    """
    Load from mock_data.json.
    File project root la irukanum: mock_data.json
    """
    try:
        with open(MOCK_DATA_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"[mock_generator] mock_data.json not found at: {MOCK_DATA_PATH}")
        return []
    except json.JSONDecodeError as e:
        print(f"[mock_generator] JSON parse error: {e}")
        return []


# ── Generate Mock Test ─────────────────────────────────────────────
def generate_mock_test(exam_name, dataset=None):
    """
    Generate mock test from mock_data.json.
    dataset param optional — if None, auto-loads from file.
    """
    if dataset is None:
        dataset = load_mock_dataset()

    if not dataset:
        return []

    pattern = get_exam_pattern(exam_name)
    questions = []

    # Filter by exam (case-insensitive)
    exam_qs = [
        q for q in dataset
        if q.get("exam", "").strip().lower() == exam_name.strip().lower()
    ]

    # Fallback: use full dataset if not enough exam-specific questions
    if len(exam_qs) < 10:
        exam_qs = dataset

    # Group by topic
    section_map = {}
    for q in exam_qs:
        topic = q.get("topic", "General").strip()
        section_map.setdefault(topic, []).append(q)

    # Pick questions per section
    for section, count in pattern.items():
        pool = section_map.get(section, [])

        # Partial match if exact not found
        if not pool:
            for key in section_map:
                if section.lower() in key.lower() or key.lower() in section.lower():
                    pool = section_map[key]
                    break

        # Last resort: all questions
        if not pool:
            pool = exam_qs

        selected = random.sample(pool, min(count, len(pool)))
        for q in selected:
            q_copy = dict(q)
            q_copy["section"] = section
            q_copy["user_answer"] = None
            q_copy["marked_for_review"] = False
            questions.append(q_copy)

    random.shuffle(questions)
    for i, q in enumerate(questions):
        q["serial"] = i + 1

    return questions


# ── Score Calculator ───────────────────────────────────────────────
def calculate_score(questions, exam_name):
    negative    = get_negative_marking(exam_name)
    correct = wrong = unattempted = 0
    section_wise = {}

    for q in questions:
        section = q.get("section", "General")
        section_wise.setdefault(section, {"correct": 0, "wrong": 0, "unattempted": 0, "score": 0.0})

        user_ans    = q.get("user_answer")
        correct_ans = q.get("answer", q.get("correct_answer", ""))

        if user_ans is None:
            unattempted += 1
            section_wise[section]["unattempted"] += 1
        elif str(user_ans).strip().upper() == str(correct_ans).strip().upper():
            correct += 1
            section_wise[section]["correct"] += 1
            section_wise[section]["score"] += 1
        else:
            wrong += 1
            section_wise[section]["wrong"] += 1
            section_wise[section]["score"] -= negative

    return {
        "total_questions": len(questions),
        "correct":         correct,
        "wrong":           wrong,
        "unattempted":     unattempted,
        "score":           round(correct - (wrong * negative), 2),
        "section_wise":    section_wise,
        "negative_marking": negative,
    }


# ── Mock History — saved to mock_history.json locally ─────────────
HISTORY_PATH = os.path.join(os.path.dirname(__file__), "mock_history.json")

def _load_history_file():
    try:
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def _save_history_file(records):
    try:
        with open(HISTORY_PATH, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, default=str)
    except Exception as e:
        print(f"[mock_generator] History save error: {e}")


def save_mock_result(exam_name, result_data, db=None):
    """Save result to mock_history.json (no MongoDB needed)."""
    import streamlit as st

    record = {
        "exam":            exam_name,
        "score":           result_data["score"],
        "correct":         result_data["correct"],
        "wrong":           result_data["wrong"],
        "unattempted":     result_data["unattempted"],
        "total_questions": result_data["total_questions"],
        "section_wise":    result_data["section_wise"],
        "timestamp":       datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "username":        st.session_state.get("user", st.session_state.get("username", "guest")),
    }

    # Also try MongoDB — if available, save there too (optional)
    try:
        from db import users
        users.database["mock_history"].insert_one(dict(record))
    except Exception:
        pass  # MongoDB optional — silently skip

    # Always save to local JSON file as backup
    records = _load_history_file()
    records.insert(0, record)
    _save_history_file(records)
    return True


def get_mock_history(username, db=None, limit=20):
    """Fetch mock history — tries MongoDB first, falls back to local JSON."""
    try:
        from db import users
        col = users.database["mock_history"]
        records = list(
            col.find({"username": username}, {"_id": 0})
            .sort("timestamp", -1)
            .limit(limit)
        )
        if records:
            return records
    except Exception:
        pass

    # Fallback: local JSON file
    all_records = _load_history_file()
    user_records = [r for r in all_records if r.get("username") == username]
    return user_records[:limit]


def get_profile_mock_stats(username, db=None):
    """Total mocks, best score, last score for Profile page."""
    history = get_mock_history(username, limit=100)
    if not history:
        return {"total_mocks": 0, "best_score": 0, "last_score": 0}
    scores = [r["score"] for r in history]
    return {
        "total_mocks": len(history),
        "best_score":  max(scores),
        "last_score":  scores[0],
    }