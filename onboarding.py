import streamlit as st
from db import users

def onboarding():

    user = st.session_state.user
    data = users.find_one({"name": user})

    if data.get("profile_completed"):
        return True  # already done

    st.title("🎉 Welcome to ExamVault")

    if "step" not in st.session_state:
        st.session_state.step = 1

    role_list = [
        "IBPS PO", "IBPS Clerk", "SBI PO", "SBI Clerk",
        "RBI Assistant", "RBI Grade B", "RRB PO", "RRB Clerk",
        "NABARD", "SIDBI", "LIC AAO", "LIC ADO",
        "IBPS SO", "SBI SO", "Insurance", "Other"
    ]

    # ── Progress Bar ──────────────────────────────────────
    st.progress(st.session_state.step / 5)
    st.caption(f"Step {st.session_state.step} of 5")
    st.markdown("---")

    # ---------- STEP 1 — Qualification ----------
    if st.session_state.step == 1:

        st.subheader("🎓 What is your highest qualification?")
        q = st.text_input("Enter your qualification (e.g. B.Com, B.Tech)")

        if st.button("Next →"):
            if q.strip() == "":
                st.warning("Please enter your qualification.")
            else:
                st.session_state.ob_qualification = q.strip()
                st.session_state.step = 2
                st.rerun()

    # ---------- STEP 2 — Why this field ----------
    elif st.session_state.step == 2:

        st.subheader("💡 Why are you choosing this field?")
        interest = st.text_input("Share your reason or motivation")

        if st.button("Next →"):
            if interest.strip() == "":
                st.warning("Please enter your reason.")
            else:
                st.session_state.ob_interest = interest.strip()
                st.session_state.step = 3
                st.rerun()

    # ---------- STEP 3 — Days to prepare ----------
    elif st.session_state.step == 3:

        st.subheader("📅 How many days do you have to prepare?")
        days = st.number_input("Number of days (minimum 60)", min_value=60, step=1)

        if st.button("Next →"):
            st.session_state.ob_days = int(days)
            st.session_state.step = 4
            st.rerun()

    # ---------- STEP 4 — Role ----------
    elif st.session_state.step == 4:

        st.subheader("🏦 Which exam role are you targeting?")
        role = st.selectbox("Select your exam", role_list)

        if st.button("Next →"):
            st.session_state.ob_role = role
            st.session_state.step = 5
            st.rerun()

    # ---------- STEP 5 — Exam Stage ----------
    elif st.session_state.step == 5:

        st.subheader("📋 Which exam stage are you preparing for?")
        stage = st.radio(
            "Select stage",
            ["Prelims", "Mains"],
            horizontal=True
        )

        if st.button("✅ Finish Setup"):

            # ── Save everything to DB ──────────────────────
            users.update_one(
                {"name": user},
                {"$set": {
                    "qualification": st.session_state.ob_qualification,
                    "interest":      st.session_state.ob_interest,
                    "days":          st.session_state.ob_days,
                    "exam":          st.session_state.ob_role,
                    "stage":         stage,
                    "profile_completed": True
                }}
            )

            # ── Pre-load into session so app.py picks it up ─
            st.session_state.role  = st.session_state.ob_role
            st.session_state.stage = stage

            # ── Clean up temp onboarding keys ──────────────
            for key in ["ob_qualification", "ob_interest", "ob_days", "ob_role", "step"]:
                st.session_state.pop(key, None)

            st.success("✅ Profile saved! Loading your exam...")
            st.rerun()

    return False