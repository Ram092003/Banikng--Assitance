import streamlit as st
from progression_engine import distribute_days
from db import users

def study_planner():
    # 1. Latest user data-vai eduppom
    user = st.session_state.user_data
    
    # 2. Ippo active-ah irukkura exam role-ai eduppom
    current_exam = st.session_state.get("role")
    
    if not current_exam:
        st.warning("Please select an exam from your profile first.")
        return

    # --- STEP 1: DYNAMIC DAYS FETCHING ---
    days = None
    # User-oda 'exams' list-la ippo namma irukkura exam-oda 'days'-ai search pannuvom
    if "exams" in user:
        for e in user["exams"]:
            if e.get("exam") == current_exam:
                days = e.get("days")
                break
    
    # Oru velai days illana, safe-ah irukka default value
    if days is None:
        days = 85

    st.markdown(f"## 📅 Study Planner: {current_exam}")
    st.info(f"Targeting {current_exam} in {days} days.")

    # --- STEP 2: EXAM-SPECIFIC PLAN STORAGE ---
    # Ellaa exam plans-aiyum 'study_plans' nu oru dictionary-la store pannuvom
    all_plans = user.get("study_plans", {})
    plan_for_this_exam = all_plans.get(current_exam)

    if not plan_for_this_exam:
        st.write(f"No plan found for **{current_exam}**. Generate one now!")
        if st.button(f"Create {days}-Day Plan"):
            # Puthiya plan generate pannuvom
            generated_plan = distribute_days(days)
            
            # Database update: 'study_plans.SBI Clerk' mathiri dynamic-ah save aagum
            users.update_one(
                {"name": user["name"]},
                {"$set": {f"study_plans.{current_exam}": generated_plan}}
            )
            
            # Session State-ai refresh pannuvom
            if "study_plans" not in st.session_state.user_data:
                st.session_state.user_data["study_plans"] = {}
            st.session_state.user_data["study_plans"][current_exam] = generated_plan
            
            st.success(f"Generated plan for {current_exam}!")
            st.rerun()

    # --- STEP 3: DISPLAY THE PLAN ---
    else:
        st.write(f"### 🗓 Adaptive Schedule for {current_exam}")
        
        cols = st.columns(3)
        for i, (topic, data) in enumerate(plan_for_this_exam.items()):
            with cols[i]:
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.1); padding:15px; border-radius:10px; border-left: 5px solid #ffd60a;">
                    <h4 style="margin:0; color:#ffd60a;">{topic}</h4>
                    <h2 style="margin:10px 0;">{data['total_days']} <span style="font-size:14px;">Days</span></h2>
                    <hr style="opacity:0.2;">
                    <p style="font-size:12px;">🟢 Easy: {data['difficulty_split']['Easy']}d</p>
                    <p style="font-size:12px;">🟡 Mod: {data['difficulty_split']['Moderate']}d</p>
                    <p style="font-size:12px;">🔴 Adv: {data['difficulty_split']['Advanced']}d</p>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑 Reset & Regenerate Plan for this Exam"):
        users.update_one({"name": user["name"]}, {"$unset": {f"study_plans.{current_exam}": ""}})
        st.rerun()