import streamlit as st
from rag.rag_engine import BankingRAG

API_KEY = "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"

rag = BankingRAG(API_KEY)


def tutor_chat():

    st.markdown("##  AI Banking Tutor")

    user_question = st.text_input("Ask your doubt")

    if user_question:

        with st.spinner("Thinking..."):

            answer = rag.tutor(user_question)

        st.write(answer)


