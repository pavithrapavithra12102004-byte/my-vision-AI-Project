import streamlit as st
from rag import ask_question

st.set_page_config(
    page_title="AI Subject Guide & Question Bank Generator",
    page_icon="📚"
)

st.title("📚 AI Subject Guide & Question Bank Generator")

st.write("Ask questions or generate study materials from your PDF.")

# -------------------------
# Session State
# -------------------------

if "answer" not in st.session_state:
    st.session_state.answer = ""

if "guide" not in st.session_state:
    st.session_state.guide = ""
if "two_mark" not in st.session_state:
    st.session_state.two_mark = ""

# -------------------------
# Ask Question
# -------------------------

question = st.text_input("Enter your question:")

if st.button("Ask"):
    if question:
        st.session_state.answer = ask_question(question)

# Always show previous answer
if st.session_state.answer:
    st.subheader("Answer")
    st.write(st.session_state.answer)

st.markdown("---")

# -------------------------
# Subject Guide
# -------------------------

st.subheader("📘 Generate Subject Guide")

if st.button("Generate Subject Guide"):

    st.session_state.guide = ask_question(
        """
Generate a complete subject guide for this module.

Include:

- Introduction
- Important Topics
- Definitions
- Advantages
- Disadvantages
- Examples
- Key Points
- Revision Notes
"""
    )

# Always show previous guide
if st.session_state.guide:
    st.subheader("Subject Guide")
    st.write(st.session_state.guide)
    st.markdown("---")

st.subheader("📝 Generate 2-Mark Questions")

if st.button("Generate 2-Mark Questions"):

    st.session_state.two_mark = ask_question(
        """
Generate 10 important 2-mark questions from this module.

Rules:
- Generate only questions.
- Do NOT generate answers.
- Number the questions from 1 to 10.
- Use only the uploaded PDF.
"""
    )

if st.session_state.two_mark:
    st.subheader("2-Mark Questions")
    st.write(st.session_state.two_mark)
    # -------------------------
# 2-Mark Questions
# -------------------------

if "two_marks" not in st.session_state:
    st.session_state.two_marks = ""

st.markdown("---")
st.subheader("📝 Generate 2-Mark Questions")

if st.button("Generate 2-Mark Questions"):

    st.session_state.two_marks = ask_question(
        """
You are an AI Question Paper Generator.

Generate ONLY 10 important 2-mark university examination questions.

Rules:
- Do not provide answers.
- Generate only questions.
- Number the questions from 1 to 10.
- Questions should be based only on the uploaded PDF.
"""
    )

if st.session_state.two_marks:
    st.subheader("📝 2-Mark Questions")
    st.write(st.session_state.two_marks)