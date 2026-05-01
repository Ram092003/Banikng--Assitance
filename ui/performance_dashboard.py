import streamlit as st
import json
from collections import Counter


def show_dashboard():

    # STEP 3 — use session_state.user_data
    user = st.session_state.user_data

    exam = user.get("exam")
    days = user.get("days")

    st.write("📘 Exam:", exam)
    st.write("📅 Study Days:", days)

    st.markdown("## 📊 Performance Dashboard")

    try:

        with open("data/student_progress.json", "r") as f:
            data = json.load(f)

    except:

        st.warning("No progress data available yet.")
        return

    attempts = data.get("attempts", [])

    if len(attempts) == 0:

        st.warning("Start practicing to see performance.")
        return

    correct = sum(1 for a in attempts if a["correct"] == True)
    wrong = sum(1 for a in attempts if a["correct"] == False)

    total = len(attempts)

    accuracy = round((correct / total) * 100, 2)

    st.write(f"Total Attempts: {total}")
    st.write(f"Correct: {correct}")
    st.write(f"Wrong: {wrong}")
    st.write(f"Accuracy: {accuracy}%")

    topics = [a["topic"] for a in attempts if a["correct"] == False]

    weak_topics = Counter(topics).most_common(5)

    st.markdown("### ⚠ Weak Topics")

    if len(weak_topics) == 0:

        st.success("No weak topics detected.")

    else:

        for t, c in weak_topics:

            st.write(f"{t} → {c} mistakes")

    st.markdown("### 📈 Accuracy Chart")

    chart_data = {
        "Correct": [correct],
        "Wrong": [wrong]
    }

    st.bar_chart(chart_data)