"""
mock_test.py
Complete Mock Test System — Fixed:
1. Empty questions guard (no max_value=0 crash)
2. Exam selector shows only current role exam
3. mock_data.json from project root
"""

import streamlit as st
import time
import json
import os
from datetime import datetime
from mock_generator import (
    generate_mock_test,
    calculate_score,
    save_mock_result,
    get_mock_history,
    get_exam_pattern,
    get_exam_duration,
    get_negative_marking,
    load_mock_dataset,
    CUTOFFS,
    EXAM_PATTERNS,
)

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────
MOCK_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

section.main > div { padding-top: 0.5rem !important; }
html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }

.mock-header {
    background: #1a1d2e;
    border-bottom: 2px solid #2563eb;
    padding: 12px 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-radius: 10px;
    margin-bottom: 16px;
}
.mock-header-title { font-size: 1.1rem; font-weight: 700; color: #f0f4ff; letter-spacing: 0.4px; }
.mock-header-exam  { font-size: 0.78rem; color: #60a5fa; font-weight: 500; }

.timer-box {
    background: linear-gradient(135deg, #1e3a5f, #1a1d2e);
    border: 1.5px solid #2563eb;
    border-radius: 10px;
    padding: 8px 18px;
    text-align: center;
    min-width: 120px;
}
.timer-label { font-size: 0.65rem; color: #94a3b8; letter-spacing: 1px; text-transform: uppercase; }
.timer-value { font-size: 1.4rem; font-weight: 700; color: #60a5fa; font-variant-numeric: tabular-nums; }
.timer-warning { color: #f59e0b !important; }
.timer-danger  { color: #ef4444 !important; }

.q-card {
    background: #1a1d2e;
    border: 1px solid #2d3560;
    border-radius: 12px;
    padding: 22px 24px;
    margin-bottom: 14px;
}
.q-meta { display: flex; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; }
.q-badge { font-size: 0.7rem; font-weight: 600; padding: 3px 10px; border-radius: 20px; letter-spacing: 0.3px; }
.badge-section { background: #1e3a8a; color: #93c5fd; }
.badge-topic   { background: #14532d; color: #86efac; }
.badge-diff    { background: #3b1f6e; color: #c4b5fd; }
.q-number { font-size: 0.78rem; color: #64748b; font-weight: 600; }
.q-text { font-size: 0.97rem; color: #e2e8f0; line-height: 1.7; margin-bottom: 18px; }

.option-btn {
    width: 100%; text-align: left;
    background: #0f1220; border: 1.5px solid #2d3560;
    border-radius: 8px; padding: 11px 16px;
    color: #cbd5e1; font-size: 0.9rem;
    font-family: 'Plus Jakarta Sans', sans-serif;
    cursor: pointer; margin-bottom: 8px;
    display: flex; align-items: center; gap: 12px;
}
.option-selected { border-color: #2563eb !important; background: #1e2f5c !important; color: #93c5fd !important; font-weight: 600; }
.option-correct  { border-color: #22c55e !important; background: #052e16 !important; color: #86efac !important; font-weight: 600; }
.option-wrong    { border-color: #ef4444 !important; background: #2d0a0a !important; color: #fca5a5 !important; font-weight: 600; }
.option-key {
    width: 26px; height: 26px; border-radius: 6px;
    background: #1e2a45; display: inline-flex;
    align-items: center; justify-content: center;
    font-weight: 700; font-size: 0.8rem; flex-shrink: 0;
}

.palette-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 5px; margin-bottom: 12px; }
.pal-btn {
    aspect-ratio: 1; border-radius: 6px; font-size: 0.72rem;
    font-weight: 700; display: flex; align-items: center;
    justify-content: center; cursor: pointer; border: none;
}
.pal-unanswered { background: #3b1717; color: #fca5a5; }
.pal-answered   { background: #052e16; color: #86efac; }
.pal-marked     { background: #3b1f6e; color: #c4b5fd; }
.pal-current    { background: #1e3a8a; color: #93c5fd; outline: 2px solid #2563eb; }

.palette-legend { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.leg-item { display: flex; align-items: center; gap: 5px; font-size: 0.7rem; color: #64748b; }
.leg-dot { width: 10px; height: 10px; border-radius: 3px; }

.stat-row { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }
.stat-card {
    flex: 1; min-width: 80px; background: #1a1d2e;
    border-radius: 10px; padding: 12px 14px;
    border: 1px solid #2d3560; text-align: center;
}
.stat-val { font-size: 1.5rem; font-weight: 700; }
.stat-lbl { font-size: 0.68rem; color: #64748b; margin-top: 2px; text-transform: uppercase; letter-spacing: 0.5px; }
.green { color: #22c55e; } .red { color: #ef4444; } .blue { color: #60a5fa; } .yellow { color: #f59e0b; }

.sec-table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
.sec-table th { color: #64748b; font-weight: 600; padding: 8px 12px; border-bottom: 1px solid #2d3560; text-align: left; }
.sec-table td { padding: 9px 12px; color: #cbd5e1; border-bottom: 1px solid #1e2538; }
.sec-table tr:last-child td { border-bottom: none; }
.sec-table .score-cell { font-weight: 700; }

.review-correct { background: #052e16; border-left: 3px solid #22c55e; padding: 10px 14px; border-radius: 0 8px 8px 0; margin-bottom: 6px; }
.review-wrong   { background: #2d0a0a; border-left: 3px solid #ef4444; padding: 10px 14px; border-radius: 0 8px 8px 0; margin-bottom: 6px; }
.review-skip    { background: #1a1d2e; border-left: 3px solid #64748b; padding: 10px 14px; border-radius: 0 8px 8px 0; margin-bottom: 6px; }

.explanation-box {
    background: #0d1526; border: 1px solid #1e3a8a;
    border-radius: 8px; padding: 14px 16px;
    font-size: 0.88rem; color: #93c5fd; line-height: 1.7; margin-top: 10px;
}

.history-row {
    display: flex; align-items: center; gap: 10px;
    padding: 10px 14px; background: #1a1d2e;
    border-radius: 8px; margin-bottom: 7px; border: 1px solid #2d3560;
}
.history-exam  { flex: 2; font-weight: 600; color: #e2e8f0; font-size: 0.88rem; }
.history-score { flex: 1; font-weight: 700; font-size: 1.05rem; }
.history-meta  { flex: 2; font-size: 0.75rem; color: #64748b; }

.cutoff-bar-bg  { background: #1e2538; border-radius: 6px; height: 12px; overflow: hidden; }
.cutoff-bar-fill { height: 100%; border-radius: 6px; }

.prog-bar-wrap  { margin-bottom: 14px; }
.prog-bar-bg    { background: #1e2538; border-radius: 6px; height: 6px; overflow: hidden; }
.prog-bar-fill  { height: 100%; border-radius: 6px; background: linear-gradient(90deg, #2563eb, #60a5fa); }
.prog-labels    { display: flex; justify-content: space-between; font-size: 0.72rem; color: #64748b; margin-top: 3px; }

.error-box {
    background: #2d0a0a; border: 1.5px solid #ef4444;
    border-radius: 10px; padding: 20px 24px; color: #fca5a5;
    font-size: 0.92rem; line-height: 1.7;
}

hr { border-color: #2d3560 !important; }
.stSelectbox > div > div { background: #1a1d2e !important; color: #e2e8f0 !important; border-color: #2d3560 !important; }
div.stButton > button {
    background: #1e3a8a !important; color: #93c5fd !important;
    border: 1.5px solid #2563eb !important; border-radius: 8px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 600 !important;
}
div.stButton > button:hover { background: #2563eb !important; color: #fff !important; }
</style>
"""


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def get_options(q):
    raw = q.get("options", {})
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, list):
        keys = ["A", "B", "C", "D"]
        return {keys[i]: v for i, v in enumerate(raw[:4])}
    return {}


def get_dataset():
    """Load from mock_data.json via mock_generator."""
    if "mock_dataset" not in st.session_state:
        data = load_mock_dataset()
        st.session_state.mock_dataset = data
    return st.session_state.mock_dataset


def init_mock_session(exam_name):
    """Initialize fresh mock test — with empty-questions guard."""
    dataset   = get_dataset()
    questions = generate_mock_test(exam_name, dataset)

    # ── FIX 1: Guard against empty questions ──
    if not questions:
        st.session_state.mock_load_error = (
            f"⚠️ No questions found for **{exam_name}**.\n\n"
            "Check:\n"
            "- `mock_data.json` project root-la irukka?\n"
            "- Questions-la `\"exam\": \"{exam_name}\"` field correct-a irukka?\n"
            "- File empty-a illaya?"
        )
        st.session_state.mock_active = False
        return

    st.session_state.mock_load_error  = None
    st.session_state.mock_questions   = questions
    st.session_state.mock_exam        = exam_name
    st.session_state.mock_current_q   = 0
    st.session_state.mock_start_time  = time.time()
    st.session_state.mock_duration    = get_exam_duration(exam_name)
    st.session_state.mock_submitted   = False
    st.session_state.mock_result      = None
    st.session_state.mock_review_mode = False
    st.session_state.mock_review_idx  = 0
    st.session_state.mock_active      = True
    st.session_state.mock_section_filter = "All"
    st.session_state.mock_show_expl   = {}
    st.session_state.mock_ai_expl     = {}


def get_remaining():
    total   = st.session_state.get("mock_duration", 3600)
    elapsed = time.time() - st.session_state.get("mock_start_time", time.time())
    return max(0, total - elapsed)


def current_section_questions():
    qs  = st.session_state.mock_questions
    sec = st.session_state.get("mock_section_filter", "All")
    if sec == "All":
        return qs
    return [q for q in qs if q.get("section") == sec]


# ─────────────────────────────────────────────
# AI Explanation
# ─────────────────────────────────────────────

def generate_ai_explanation(question_dict):
    try:
        import anthropic
        client = anthropic.Anthropic()
        opts      = get_options(question_dict)
        opts_text = "\n".join([f"({k}) {v}" for k, v in opts.items()])
        correct   = question_dict.get("answer", question_dict.get("correct_answer", ""))

        prompt = f"""You are an expert Banking Exam coach. Give a clear, step-by-step explanation.

Question: {question_dict.get('question', '')}
Options:
{opts_text}
Correct Answer: ({correct})
Dataset Explanation: {question_dict.get('explanation', 'Not available')}

Provide:
1. Why correct answer is right
2. Why other options are wrong
3. Shortcut/trick if applicable
Max 150 words."""

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    except Exception as e:
        return f"⚠️ AI explanation error: {str(e)}"


# ─────────────────────────────────────────────
# Page: Exam Selector
# ─────────────────────────────────────────────

def show_exam_selector():
    st.markdown(MOCK_CSS, unsafe_allow_html=True)

    # ── FIX 2: Show ONLY current role exam ──
    current_role = st.session_state.get("role", "IBPS Clerk")

    st.markdown(f"""
    <div class='mock-header'>
        <div>
            <div class='mock-header-title'>📝 Mock Test</div>
            <div class='mock-header-exam'>{current_role} — Full Length Mock</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Show error if previous load failed
    err = st.session_state.get("mock_load_error")
    if err:
        st.markdown(f"<div class='error-box'>{err}</div>", unsafe_allow_html=True)
        st.session_state.mock_load_error = None

    # Info card for current exam
    pattern = get_exam_pattern(current_role)
    total_q = sum(pattern.values())
    dur_min = get_exam_duration(current_role) // 60
    neg     = get_negative_marking(current_role)

    sections_html = "".join(
        f'<span class="q-badge badge-section" style="margin-right:6px;">{s}: {c}</span>'
        for s, c in pattern.items()
    )

    st.markdown(f"""
    <div class='q-card'>
        <div style='font-size:1.15rem;font-weight:700;color:#e2e8f0;margin-bottom:10px;'>
            🏦 {current_role}
        </div>
        <div style='font-size:0.85rem;color:#94a3b8;margin-bottom:12px;'>
            📋 {total_q} Questions &nbsp;|&nbsp;
            ⏱️ {dur_min} Minutes &nbsp;|&nbsp;
            ➖ {neg} Negative Marking
        </div>
        <div style='margin-bottom:10px;'>{sections_html}</div>
        <div style='font-size:0.8rem;color:#64748b;'>
            ✅ Questions load from <b>mock_data.json</b> &nbsp;|&nbsp;
            🔄 Unlimited retests allowed
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("🚀 Start Mock Test", use_container_width=True):
            init_mock_session(current_role)
            st.rerun()

    # Mock History
    st.markdown("---")
    st.markdown("### 📊 My Mock History")
    username = st.session_state.get("user", st.session_state.get("username", "guest"))
    history  = get_mock_history(username, limit=10)

    if not history:
        st.markdown("<div style='color:#64748b;font-size:0.88rem;'>No mock tests yet. Start your first mock above!</div>", unsafe_allow_html=True)
    else:
        for rec in history:
            ts    = rec.get("timestamp", "")
            if hasattr(ts, "strftime"):
                ts = ts.strftime("%d %b %Y, %I:%M %p")
            score = rec.get("score", 0)
            color = "#22c55e" if score > 60 else "#f59e0b" if score > 40 else "#ef4444"
            st.markdown(f"""
            <div class='history-row'>
                <div class='history-exam'>{rec.get('exam','—')}</div>
                <div class='history-score' style='color:{color};'>{score}</div>
                <div class='history-meta'>✅ {rec.get('correct',0)} &nbsp;❌ {rec.get('wrong',0)} &nbsp;⏭️ {rec.get('unattempted',0)}</div>
                <div class='history-meta'>{ts}</div>
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Page: Mock Test UI
# ─────────────────────────────────────────────

def show_mock_test():
    st.markdown(MOCK_CSS, unsafe_allow_html=True)

    qs          = st.session_state.mock_questions
    exam        = st.session_state.mock_exam
    current_idx = st.session_state.mock_current_q
    remaining   = get_remaining()

    # ── FIX 1: Guard — questions empty la crash avoid ──
    if not qs:
        st.markdown("<div class='error-box'>❌ No questions loaded. Back to selector.</div>", unsafe_allow_html=True)
        if st.button("⬅ Back"):
            st.session_state.mock_active = False
            st.rerun()
        return

    # Auto-submit on timeout
    if remaining <= 0 and not st.session_state.mock_submitted:
        submit_mock()
        st.rerun()

    timer_class = "timer-value"
    if remaining < 300:   timer_class += " timer-danger"
    elif remaining < 600: timer_class += " timer-warning"

    answered = sum(1 for q in qs if q.get("user_answer") is not None)
    total    = len(qs)

    st.markdown(f"""
    <div class='mock-header'>
        <div>
            <div class='mock-header-title'>📝 {exam} — Mock Test</div>
            <div class='mock-header-exam'>Q {current_idx + 1} of {total} &nbsp;|&nbsp; {answered} Answered</div>
        </div>
        <div class='timer-box'>
            <div class='timer-label'>TIME LEFT</div>
            <div class='{timer_class}'>{fmt_time(remaining)}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    pct = int((answered / total) * 100) if total else 0
    st.markdown(f"""
    <div class='prog-bar-wrap'>
        <div class='prog-bar-bg'><div class='prog-bar-fill' style='width:{pct}%;'></div></div>
        <div class='prog-labels'><span>{answered} Answered</span><span>{total - answered} Remaining</span></div>
    </div>
    """, unsafe_allow_html=True)

    left_col, right_col = st.columns([3, 1])

    with right_col:
        show_palette(qs, current_idx)
        st.markdown("---")
        if st.button("🏁 Submit Test", key="submit_test"):
            submit_mock()
            st.rerun()

    with left_col:
        sections     = ["All"] + list(dict.fromkeys(q.get("section", "General") for q in qs))
        current_sec  = st.session_state.get("mock_section_filter", "All")
        if current_sec not in sections:
            current_sec = "All"

        selected_sec = st.selectbox("Section", sections, index=sections.index(current_sec), key="sec_select")
        st.session_state.mock_section_filter = selected_sec

        filtered = current_section_questions()
        if not filtered:
            st.info("No questions in this section.")
            return

        # Clamp current_idx to filtered list length
        if current_idx >= len(filtered):
            current_idx = 0
            st.session_state.mock_current_q = 0

        q          = filtered[current_idx]
        global_idx = qs.index(q)
        opts       = get_options(q)

        st.markdown(f"""
        <div class='q-card'>
            <div class='q-meta'>
                <span class='q-badge badge-section'>{q.get('section','General')}</span>
                <span class='q-badge badge-topic'>{q.get('topic','—')}</span>
                <span class='q-badge badge-diff'>{q.get('difficulty','Medium')}</span>
                <span class='q-number' style='margin-left:auto;'>Q{q.get('serial', global_idx+1)}</span>
            </div>
            <div class='q-text'>{q.get('question','')}</div>
        </div>
        """, unsafe_allow_html=True)

        user_ans = q.get("user_answer")
        for key, val in opts.items():
            prefix = "✓ " if user_ans == key else ""
            if st.button(f"{prefix}{key}. {val}", key=f"opt_{global_idx}_{key}", use_container_width=True):
                qs[global_idx]["user_answer"] = key
                st.session_state.mock_questions = qs
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        nav1, nav2, nav3, nav4 = st.columns(4)
        with nav1:
            if st.button("⬅ Prev", key="prev_q", disabled=(current_idx == 0)):
                st.session_state.mock_current_q = current_idx - 1; st.rerun()
        with nav2:
            if st.button("➡ Next", key="next_q", disabled=(current_idx >= len(filtered) - 1)):
                st.session_state.mock_current_q = current_idx + 1; st.rerun()
        with nav3:
            mark_label = "🔖 Unmark" if q.get("marked_for_review") else "🔖 Mark Review"
            if st.button(mark_label, key="mark_q"):
                qs[global_idx]["marked_for_review"] = not q.get("marked_for_review", False)
                st.session_state.mock_questions = qs; st.rerun()
        with nav4:
            if st.button("🗑 Clear", key="clear_ans"):
                qs[global_idx]["user_answer"] = None
                st.session_state.mock_questions = qs; st.rerun()


# ─────────────────────────────────────────────
# Palette
# ─────────────────────────────────────────────

def show_palette(qs, current_idx):
    st.markdown("<div style='font-size:0.8rem;font-weight:700;color:#94a3b8;margin-bottom:8px;'>QUESTION PALETTE</div>", unsafe_allow_html=True)

    palette_html = "<div class='palette-grid'>"
    for i, q in enumerate(qs):
        if i == current_idx:
            cls = "pal-btn pal-current"
        elif q.get("user_answer") is not None:
            cls = "pal-btn pal-answered"
        elif q.get("marked_for_review"):
            cls = "pal-btn pal-marked"
        else:
            cls = "pal-btn pal-unanswered"
        palette_html += f"<div class='{cls}'>{q.get('serial', i+1)}</div>"
    palette_html += "</div>"
    st.markdown(palette_html, unsafe_allow_html=True)

    # ── FIX 1: Guard max_value ──
    total_qs = len(qs)
    if total_qs > 0:
        safe_val = min(current_idx + 1, total_qs)
        jump = st.number_input(
            "Jump to Q#",
            min_value=1,
            max_value=total_qs,
            value=safe_val,
            key="palette_jump"
        )
        if st.button("Go", key="palette_go"):
            st.session_state.mock_current_q = int(jump) - 1
            st.rerun()

    st.markdown("""
    <div class='palette-legend'>
        <div class='leg-item'><div class='leg-dot' style='background:#052e16;'></div>Answered</div>
        <div class='leg-item'><div class='leg-dot' style='background:#3b1717;'></div>Not Answered</div>
        <div class='leg-item'><div class='leg-dot' style='background:#3b1f6e;'></div>Marked</div>
        <div class='leg-item'><div class='leg-dot' style='background:#1e3a8a;'></div>Current</div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Submit
# ─────────────────────────────────────────────

def submit_mock():
    qs     = st.session_state.mock_questions
    exam   = st.session_state.mock_exam
    result = calculate_score(qs, exam)

    st.session_state.mock_result    = result
    st.session_state.mock_submitted = True
    st.session_state.mock_active    = False

    save_mock_result(exam, result)

    try:
        from utils import save_result
        save_result(exam=exam, score=result["score"], correct=result["correct"],
                    wrong=result["wrong"], total=result["total_questions"], mode="mock_test")
    except Exception:
        pass


# ─────────────────────────────────────────────
# Page: Result
# ─────────────────────────────────────────────

def show_result_page():
    st.markdown(MOCK_CSS, unsafe_allow_html=True)

    result  = st.session_state.mock_result
    exam    = st.session_state.mock_exam

    if not result:
        st.error("No result found.")
        return

    score    = result["score"]
    correct  = result["correct"]
    wrong    = result["wrong"]
    unatt    = result["unattempted"]
    total_q  = result["total_questions"]
    sec_wise = result.get("section_wise", {})
    score_color = "#22c55e" if score > 60 else "#f59e0b" if score > 40 else "#ef4444"

    st.markdown(f"""
    <div class='mock-header'>
        <div>
            <div class='mock-header-title'>🏆 Test Completed — {exam}</div>
            <div class='mock-header-exam'>Your detailed performance report</div>
        </div>
        <div class='timer-box'>
            <div class='timer-label'>FINAL SCORE</div>
            <div class='timer-value' style='color:{score_color};'>{score}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    accuracy = round((correct / max(correct + wrong, 1)) * 100, 1)
    st.markdown(f"""
    <div class='stat-row'>
        <div class='stat-card'><div class='stat-val blue'>{total_q}</div><div class='stat-lbl'>Total Qs</div></div>
        <div class='stat-card'><div class='stat-val green'>{correct}</div><div class='stat-lbl'>Correct</div></div>
        <div class='stat-card'><div class='stat-val red'>{wrong}</div><div class='stat-lbl'>Wrong</div></div>
        <div class='stat-card'><div class='stat-val yellow'>{unatt}</div><div class='stat-lbl'>Skipped</div></div>
        <div class='stat-card'><div class='stat-val blue'>{accuracy}%</div><div class='stat-lbl'>Accuracy</div></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📊 Section-wise Analysis")
    rows = ""
    for sec, data in sec_wise.items():
        s = round(data.get("score", 0), 2)
        c = "#22c55e" if s > 0 else "#ef4444"
        rows += f"<tr><td><b>{sec}</b></td><td class='green'>{data.get('correct',0)}</td><td class='red'>{data.get('wrong',0)}</td><td class='yellow'>{data.get('unattempted',0)}</td><td class='score-cell' style='color:{c};'>{s}</td></tr>"

    st.markdown(f"""
    <div class='q-card'>
        <table class='sec-table'>
            <thead><tr><th>Section</th><th>Correct</th><th>Wrong</th><th>Skipped</th><th>Score</th></tr></thead>
            <tbody>{rows}</tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🎯 Cutoff Comparison")
    cutoffs = CUTOFFS.get(exam, {})
    if cutoffs:
        html = "<div class='q-card'>"
        for cat, cutoff_val in cutoffs.items():
            passed    = score >= cutoff_val
            bar_color = "#22c55e" if passed else "#ef4444"
            pct       = min(100, int((score / max(total_q, 1)) * 100))
            status    = "✅ Cleared" if passed else "❌ Below Cutoff"
            html += f"""
            <div style='margin-bottom:14px;'>
                <div style='display:flex;justify-content:space-between;font-size:0.82rem;margin-bottom:4px;'>
                    <span style='color:#e2e8f0;font-weight:600;'>{cat}</span>
                    <span>Cutoff: <b style='color:#f59e0b;'>{cutoff_val}</b> &nbsp; Score: <b style='color:{bar_color};'>{score}</b> &nbsp; {status}</span>
                </div>
                <div class='cutoff-bar-bg'><div class='cutoff-bar-fill' style='width:{pct}%;background:{bar_color};'></div></div>
            </div>"""
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

    st.markdown("---")
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("🔍 Review Answers", key="go_review"):
            st.session_state.mock_review_mode = True
            st.session_state.mock_review_idx  = 0
            st.rerun()
    with c2:
        if st.button("🔄 Retest Same Pattern", key="retest"):
            init_mock_session(exam); st.rerun()
    with c3:
        if st.button("🏠 Back to Home", key="back_home"):
            st.session_state.mock_active    = False
            st.session_state.mock_submitted = False
            st.session_state.mock_result    = None
            st.rerun()


# ─────────────────────────────────────────────
# Page: Review
# ─────────────────────────────────────────────

def show_review_mode():
    st.markdown(MOCK_CSS, unsafe_allow_html=True)

    qs  = st.session_state.mock_questions
    idx = st.session_state.mock_review_idx

    # Guard
    if not qs or idx >= len(qs):
        st.session_state.mock_review_mode = False
        st.rerun()
        return

    q           = qs[idx]
    opts        = get_options(q)
    user_ans    = q.get("user_answer")
    correct_ans = q.get("answer", q.get("correct_answer", ""))
    section     = q.get("section", "General")

    st.markdown(f"""
    <div class='mock-header'>
        <div>
            <div class='mock-header-title'>🔍 Review Mode — {st.session_state.mock_exam}</div>
            <div class='mock-header-exam'>Q {idx+1} of {len(qs)}</div>
        </div>
        <span class='q-badge badge-section'>{section}</span>
    </div>
    """, unsafe_allow_html=True)

    if user_ans is None:
        status = "<div class='review-skip'>⏭️ <b>Skipped</b> — Not attempted.</div>"
    elif str(user_ans).upper() == str(correct_ans).upper():
        status = f"<div class='review-correct'>✅ <b>Correct!</b> Your answer: <b>({user_ans})</b></div>"
    else:
        status = f"<div class='review-wrong'>❌ <b>Wrong.</b> Your answer: <b>({user_ans})</b> &nbsp;|&nbsp; Correct: <b>({correct_ans})</b></div>"
    st.markdown(status, unsafe_allow_html=True)

    st.markdown(f"<div class='q-card'><div class='q-text'>{q.get('question','')}</div></div>", unsafe_allow_html=True)

    for key, val in opts.items():
        if key == correct_ans:    cls = "option-btn option-correct"
        elif key == user_ans:     cls = "option-btn option-wrong"
        else:                     cls = "option-btn"
        st.markdown(f"<div class='{cls}'><span class='option-key'>{key}</span>{val}</div>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    expl_key = f"expl_{idx}"
    ai_key   = f"ai_{idx}"

    with col_a:
        if st.button("📖 Show Explanation", key=f"show_expl_{idx}"):
            st.session_state.mock_show_expl = st.session_state.get("mock_show_expl", {})
            st.session_state.mock_show_expl[expl_key] = True
            st.rerun()
    with col_b:
        if st.button("🤖 AI Explanation", key=f"ai_expl_{idx}"):
            with st.spinner("Generating..."):
                ai_text = generate_ai_explanation(q)
                st.session_state.mock_ai_expl = st.session_state.get("mock_ai_expl", {})
                st.session_state.mock_ai_expl[ai_key] = ai_text
            st.rerun()

    if st.session_state.get("mock_show_expl", {}).get(expl_key):
        st.markdown(f"<div class='explanation-box'><b style='color:#93c5fd;'>📖 Explanation:</b><br>{q.get('explanation','No explanation available.')}</div>", unsafe_allow_html=True)

    if st.session_state.get("mock_ai_expl", {}).get(ai_key):
        st.markdown(f"<div class='explanation-box' style='border-color:#7c3aed;'><b style='color:#c4b5fd;'>🤖 AI Explanation:</b><br>{st.session_state.mock_ai_expl[ai_key]}</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    n1, n2, n3 = st.columns(3)
    with n1:
        if st.button("⬅ Prev", key="rev_prev", disabled=(idx == 0)):
            st.session_state.mock_review_idx -= 1; st.rerun()
    with n2:
        if st.button("➡ Next", key="rev_next", disabled=(idx >= len(qs) - 1)):
            st.session_state.mock_review_idx += 1; st.rerun()
    with n3:
        if st.button("📊 Back to Results", key="rev_back"):
            st.session_state.mock_review_mode = False; st.rerun()


# ─────────────────────────────────────────────
# Router
# ─────────────────────────────────────────────

def show_mock_test_page():
    if "mock_active"    not in st.session_state: st.session_state.mock_active    = False
    if "mock_submitted" not in st.session_state: st.session_state.mock_submitted = False
    if "mock_review_mode" not in st.session_state: st.session_state.mock_review_mode = False

    active    = st.session_state.mock_active
    submitted = st.session_state.mock_submitted
    review    = st.session_state.mock_review_mode

    if   not active and not submitted: show_exam_selector()
    elif active and not submitted:     show_mock_test()
    elif submitted and review:         show_review_mode()
    elif submitted and not review:     show_result_page()
    else:                              show_exam_selector()