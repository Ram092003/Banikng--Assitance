import streamlit as st
import json
from rag.rag_engine import BankingRAG

# Model-ai cache panna oru helper function
@st.cache_resource
def get_rag_instance(api_key):
    return BankingRAG(api_key)

def show_learning_page(topic, subtopic):
    # API Key and RAG Initialization
    API_KEY = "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"
    rag = get_rag_instance(API_KEY)

    st.markdown("## 🎥 Learning Section")
    st.write(f"### {topic} → {subtopic}")
    st.markdown("---")

    # ---------- DOUBT SECTION ----------
    st.markdown("### 🤖 Ask Doubt")
    doubt = st.text_input("Ask your doubt", placeholder="e.g., Explain the formula for this topic")

    if st.button("Ask AI"):
        if doubt.strip():
            with st.spinner("Thinking..."):
                prompt = f"""
                You are a banking exam tutor.
                Student is studying:
                Topic: {topic}
                Subtopic: {subtopic}
                Student doubt: {doubt}
                Rules:
                - Answer ONLY related to this subtopic
                - Explain clearly
                - Use simple banking exam examples
                """
                try:
                    answer = rag.tutor(prompt)
                    st.success(answer)
                except Exception as e:
                    st.error("AI is currently busy. Please try again.")

    st.markdown("---")

    # ---------- VIDEOS SECTION ----------
    st.markdown("### 📺 Learning Videos")

    # Video data-vai safe-ah load pannuvom
    try:
        with open("data/youtube_links.json", "r") as f:
            data = json.load(f)
        # Topic and Subtopic check
        videos = data.get(topic, {}).get(subtopic, [])
    except Exception:
        videos = []

    # Filter: URL illatha empty strings-ai remove pannuvom
    valid_videos = [v for v in videos if v.get("url") and v.get("url").strip() != ""]

    if not valid_videos:
        # Video illatha topic-ku intha message mattum varum, media error varaathu
        st.info(f"No videos available yet for **{subtopic}**. You can use the AI Tutor above for explanations.")
    else:
        # Video iruntha mattum display aagum
        cols = st.columns(len(valid_videos) if len(valid_videos) < 3 else 2)
        for i, v in enumerate(valid_videos):
            with cols[i % 2]:
                st.caption(f"📽 {v.get('title', 'Video Tutorial')}")
                try:
                    st.video(v["url"])
                except Exception:
                    st.error("Could not load this video. Please check your connection.")

    if st.button("⬅ Back to Topics"):
        st.session_state.nav = "subtopic"
        st.rerun()