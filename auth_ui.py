import streamlit as st
from auth_backend import register_user, login_user

def show_auth():

    # 🔥 NEW UI STYLE (Light Blue + White Center)
    st.markdown("""
    <style>

    /* 🔵 FULL BACKGROUND */
    .stApp {
        background: linear-gradient(135deg, #cce7ff, #99ccff);
    }

    /* ⚪ CENTER BOX */
    .auth-box {
        background: white;
        border-radius: 15px;
        padding: 30px;
        width: 400px;
        margin: auto;
        margin-top: 80px;
        box-shadow: 0px 8px 25px rgba(0,0,0,0.15);
    }

    /* 🔵 TITLE */
    .auth-title {
        text-align: center;
        font-size: 26px;
        font-weight: bold;
        color: #0a1f44;
        margin-bottom: 20px;
    }

    /* 🔹 INPUT */
    .stTextInput input {
        background-color: #e6f2ff !important;
        color: black !important;
        border-radius: 8px !important;
    }

    /* 🔹 BUTTON */
    div.stButton > button {
        background: linear-gradient(135deg, #4da6ff, #1a75ff);
        color: white;
        border-radius: 8px;
        font-weight: bold;
    }

    div.stButton > button:hover {
        background: linear-gradient(135deg, #1a75ff, #0047b3);
    }

    </style>
    """, unsafe_allow_html=True)

    # 🔥 BOX START
    st.markdown('<div class="auth-box">', unsafe_allow_html=True)

    st.markdown('<div class="auth-title">🔐 Login / Register</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Login", "Register"])

    # ---------- LOGIN ----------
    with tab1:

        name = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login"):

            if login_user(name, password):
                st.session_state.logged_in = True
                st.session_state.user = name
                st.session_state.show_welcome = True   # ← NEW: trigger welcome screen
                st.rerun()
            else:
                st.error("Invalid Username or Password")

    # ---------- REGISTER ----------
    with tab2:

        name = st.text_input("Username", key="reg_user")
        password = st.text_input("Password", type="password", key="reg_pass")

        if st.button("Register"):

            if register_user(name, password):
                st.session_state.logged_in = True
                st.session_state.user = name
                st.session_state.show_welcome = True   # ← NEW: trigger welcome screen
                st.rerun()
            else:
                st.error("User already exists")

    # 🔥 BOX END
    st.markdown('</div>', unsafe_allow_html=True)