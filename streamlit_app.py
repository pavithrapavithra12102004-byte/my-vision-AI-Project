
import streamlit as st
import tempfile

from rag import ask_question, load_pdf
from pdf_generator import create_pdf


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="VisionAI | AI Study Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

/* =====================================================
   MAIN APP
   ===================================================== */

.stApp {
    background:
        radial-gradient(
            circle at 85% 10%,
            rgba(111, 76, 255, 0.18),
            transparent 30%
        ),
        radial-gradient(
            circle at 10% 90%,
            rgba(255, 193, 7, 0.08),
            transparent 28%
        ),
        #090b14;

    color: #f5f5f5;
}


/* =====================================================
   SIDEBAR
   ===================================================== */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #0d1020 0%,
        #11152a 100%
    );

    border-right: 1px solid rgba(255,255,255,0.08);
}

[data-testid="stSidebar"] * {
    color: #f5f5f5;
}


/* =====================================================
   HIDE STREAMLIT DEFAULT
   ===================================================== */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    background: transparent;
}


/* =====================================================
   MAIN CONTENT
   ===================================================== */

.block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1250px;
}


/* =====================================================
   BRAND
   ===================================================== */

.vision-brand {
    font-size: 30px;
    font-weight: 800;
    letter-spacing: 1px;
    color: #ffffff;
    margin-bottom: 4px;
}

.vision-brand span {
    color: #f6c945;
}

.vision-subtitle {
    font-size: 12px;
    color: #9298ad;
    letter-spacing: 2px;
    text-transform: uppercase;
}


/* =====================================================
   HERO
   ===================================================== */

.hero {
    padding: 45px;
    border-radius: 24px;

    background: linear-gradient(
        135deg,
        rgba(40, 33, 86, 0.95),
        rgba(18, 21, 42, 0.95)
    );

    border: 1px solid rgba(255,255,255,0.09);

    box-shadow:
        0 20px 60px rgba(0,0,0,0.35);

    margin-bottom: 30px;
}

.hero-badge {
    display: inline-block;
    padding: 7px 13px;
    border-radius: 20px;

    background: rgba(246,201,69,0.12);
    border: 1px solid rgba(246,201,69,0.25);

    color: #f6c945;

    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.hero h1 {
    font-size: 46px;
    line-height: 1.1;

    margin-top: 20px;
    margin-bottom: 15px;

    color: #ffffff;
}

.hero h1 span {
    color: #f6c945;
}

.hero p {
    font-size: 17px;
    color: #aeb4c7;

    max-width: 700px;
    line-height: 1.7;
}


/* =====================================================
   FEATURE CARDS
   ===================================================== */

.feature-card {
    padding: 25px;
    min-height: 170px;

    border-radius: 20px;

    background: rgba(22,25,43,0.9);

    border: 1px solid rgba(255,255,255,0.07);
}

.feature-icon {
    font-size: 30px;
    margin-bottom: 15px;
}

.feature-title {
    font-size: 19px;
    font-weight: 700;
    color: #ffffff;
}

.feature-text {
    margin-top: 8px;

    font-size: 13px;
    color: #9298ad;

    line-height: 1.5;
}


/* =====================================================
   STATUS CARDS
   ===================================================== */

.status-card {
    padding: 22px;

    border-radius: 18px;

    background: rgba(18, 22, 38, 0.9);

    border: 1px solid rgba(246,201,69,0.16);
}

.status-title {
    font-size: 14px;

    color: #9298ad;

    text-transform: uppercase;
    letter-spacing: 1px;
}

.status-value {
    font-size: 21px;
    font-weight: 700;

    color: #ffffff;

    margin-top: 8px;
}

.online {
    color: #63e6be;
    font-weight: 700;
}


/* =====================================================
   SECTION TITLE
   ===================================================== */

.section-title {
    font-size: 25px;
    font-weight: 750;

    color: #ffffff;

    margin-top: 35px;
    margin-bottom: 18px;
}

.section-title span {
    color: #f6c945;
}


/* =====================================================
   BUTTONS
   ===================================================== */

.stButton > button {
    border-radius: 12px;

    border: 1px solid rgba(246,201,69,0.35);

    background: #f6c945;

    color: #10121c;

    font-weight: 750;

    padding: 10px 22px;

    transition: 0.2s;
}

.stButton > button:hover {
    background: #ffd95a;

    border-color: #ffd95a;

    transform: translateY(-2px);
}


/* =====================================================
   INPUT
   ===================================================== */

.stTextInput input {
    background: #151827;

    color: white;

    border: 1px solid rgba(255,255,255,0.10);

    border-radius: 12px;
}

.stTextInput input:focus {
    border-color: #f6c945;

    box-shadow: 0 0 0 1px #f6c945;
}


/* =====================================================
   INFO BOX
   ===================================================== */

.info-card {
    padding: 25px;

    border-radius: 18px;

    background: rgba(22,25,43,0.9);

    border: 1px solid rgba(255,255,255,0.08);
}
/* =====================================================
   HOME ACTION BUTTONS
   ===================================================== */

.home-action {
    padding: 18px 20px;
    border-radius: 16px;

    background: rgba(246,201,69,0.07);

    border: 1px solid rgba(246,201,69,0.18);

    text-align: center;

    margin-bottom: 10px;
}

.home-action-icon {
    font-size: 28px;
    margin-bottom: 8px;
}

.home-action-title {
    font-size: 16px;
    font-weight: 700;
    color: #ffffff;
}

.home-action-text {
    font-size: 12px;
    color: #9298ad;
    margin-top: 5px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

if "answer" not in st.session_state:
    st.session_state.answer = ""

if "guide" not in st.session_state:
    st.session_state.guide = ""

if "two_mark" not in st.session_state:
    st.session_state.two_mark = ""

if "five_mark" not in st.session_state:
    st.session_state.five_mark = ""

if "ten_mark" not in st.session_state:
    st.session_state.ten_mark = ""

if "question_paper" not in st.session_state:
    st.session_state.question_paper = ""

if "chapter_questions" not in st.session_state:
    st.session_state.chapter_questions = ""

if "mcq" not in st.session_state:
    st.session_state.mcq = ""

if "blooms" not in st.session_state:
    st.session_state.blooms = ""

if "pdf_loaded" not in st.session_state:
    st.session_state.pdf_loaded = False


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("""
<div class="vision-brand">
    ✦ VIS<span>ION</span>AI
</div>

<div class="vision-subtitle">
    AI Study Workspace
</div>
""", unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### 🧭 NAVIGATION")

    page = st.radio(
        "Go to:",
        [
            "⌂ Home",
            "📄 Study Material",
            "✦ Ask VisionAI",
            "📘 Subject Guide",
            "📝 Exam Questions",
            "🎯 MCQ Generator",
            "📚 Chapter Wise",
            "🔬 Bloom's Taxonomy",
            "📥 Downloads"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("""
<div style="
    padding:15px;
    border-radius:14px;
    background:rgba(99,230,190,0.08);
    border:1px solid rgba(99,230,190,0.15);
">

<span style="
    color:#63e6be;
    font-weight:700;
">
● AI SYSTEM ONLINE
</span>

<br>

<span style="
    color:#858ba0;
    font-size:12px;
">
VisionAI RAG Engine
</span>

</div>
""", unsafe_allow_html=True)


# =========================================================
# HOME PAGE
# =========================================================

if page == "⌂ Home":

    st.markdown("""
<div class="hero">

<div class="hero-badge">
✦ AI STUDY COMPANION
</div>

<h1>
Turn your <span>PDF</span><br>
into knowledge.
</h1>

<p>
Upload your study material and let VisionAI
transform it into answers, subject guides,
examination questions and personalized
learning resources.
</p>

</div>
""", unsafe_allow_html=True)
           # =====================================================
    # QUICK ACTIONS
    # =====================================================

    st.markdown(
        '<div class="section-title">Quick <span>Actions</span></div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="home-action">
                <div class="home-action-icon">📄</div>
                <div class="home-action-title">Study Material</div>
                <div class="home-action-text">
                    Upload your PDF and build your AI knowledge base.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="home-action">
                <div class="home-action-icon">✦</div>
                <div class="home-action-title">Ask VisionAI</div>
                <div class="home-action-text">
                    Ask questions and get answers directly from your study material.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="home-action">
                <div class="home-action-icon">🎯</div>
                <div class="home-action-title">Exam Preparation</div>
                <div class="home-action-text">
                    Generate MCQs, exam questions and question papers.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    # =====================================================
    # STUDY TOOLS
    # =====================================================

    st.markdown(
        '<div class="section-title">Study <span>Tools</span></div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)


    # LEARN
    with col1:

        st.markdown("""
<div class="feature-card">

<div class="feature-icon">
📘
</div>

<div class="feature-title">
Learn
</div>

<div class="feature-text">
Generate subject guides, summaries
and explanations from your PDF.
</div>

</div>
""", unsafe_allow_html=True)


    # PRACTICE
    with col2:

        st.markdown("""
<div class="feature-card">

<div class="feature-icon">
🎯
</div>

<div class="feature-title">
Practice
</div>

<div class="feature-text">
Create 2-mark, 5-mark, 10-mark,
MCQ and chapter-wise questions.
</div>

</div>
""", unsafe_allow_html=True)


    # PREPARE
    with col3:

        st.markdown("""
<div class="feature-card">

<div class="feature-icon">
🧠
</div>

<div class="feature-title">
Prepare
</div>

<div class="feature-text">
Build question papers and study
resources for examination preparation.
</div>

</div>
""", unsafe_allow_html=True)


    # =====================================================
    # SYSTEM STATUS
    # =====================================================

    st.markdown(
        '<div class="section-title">System <span>Status</span></div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)


    # AI ENGINE
    with c1:

        st.markdown("""
<div class="status-card">

<div class="status-title">
AI Engine
</div>

<div class="status-value">
<span class="online">
● ONLINE
</span>
</div>

</div>
""", unsafe_allow_html=True)


    # RAG SYSTEM
    with c2:

        st.markdown("""
<div class="status-card">

<div class="status-title">
RAG System
</div>

<div class="status-value">
<span class="online">
● READY
</span>
</div>

</div>
""", unsafe_allow_html=True)


    # PDF KNOWLEDGE
    with c3:

        if st.session_state.pdf_loaded:
            pdf_status = """
<span class="online">
● LOADED
</span>
"""
        else:
            pdf_status = "● Waiting for PDF"

        st.markdown(f"""
<div class="status-card">

<div class="status-title">
PDF Knowledge
</div>

<div class="status-value">
{pdf_status}
</div>

</div>
""", unsafe_allow_html=True)


# =========================================================
# STUDY MATERIAL / UPLOAD PDF
# =========================================================

elif page == "📄 Study Material":

    st.header("📄 Study Material")

    st.write(
        "Upload your subject PDF to give VisionAI the "
        "knowledge required for answering questions."
    )

    uploaded_file = st.file_uploader(
        "📂 Upload your PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as tmp:

            tmp.write(uploaded_file.getvalue())
            pdf_path = tmp.name

        with st.spinner("📚 Processing your PDF..."):

            load_pdf(pdf_path)

        st.session_state.pdf_loaded = True

        st.success(
            f"✅ {uploaded_file.name} uploaded successfully!"
        )

        st.markdown("""
<div class="info-card">

<h3>📚 PDF Knowledge Ready</h3>

<p>
Your PDF has been loaded into the VisionAI
RAG system. You can now use Ask VisionAI,
Subject Guide, Question Generators, MCQ,
Chapter-wise Questions and Bloom's Taxonomy.
</p>

</div>
""", unsafe_allow_html=True)

    else:

        if st.session_state.pdf_loaded:

            st.success(
                "✅ A PDF is already loaded. "
                "You can continue using the study tools."
            )

        else:

            st.info(
                "📄 Please upload a PDF to begin."
            )


# =========================================================
# ASK VISIONAI
# =========================================================

elif page == "✦ Ask VisionAI":

    st.header("✦ Ask VisionAI")

    if not st.session_state.pdf_loaded:

        st.warning("⚠️ Please upload a PDF first.")

    else:

        question = st.text_input(
            "Enter your question:",
            placeholder="Ask something about your PDF..."
        )

        if st.button(
            "Ask VisionAI",
            key="ask_button"
        ):

            if question.strip():

                with st.spinner("🤖 Thinking..."):

                    st.session_state.answer = ask_question(
                        question
                    )

            else:

                st.warning(
                    "Please enter a question."
                )

        if st.session_state.answer:

            st.markdown("---")

            st.subheader("💡 Answer")

            st.write(
                st.session_state.answer
            )


# =========================================================
# SUBJECT GUIDE
# =========================================================

elif page == "📘 Subject Guide":

    st.header("📘 Subject Guide Generator")

    if not st.session_state.pdf_loaded:

        st.warning("⚠️ Please upload a PDF first.")

    else:

        if st.button(
            "📘 Generate Subject Guide",
            key="guide_button"
        ):

            with st.spinner(
                "📘 Generating Subject Guide..."
            ):

                st.session_state.guide = ask_question(
    """
You are generating a formal academic Subject Guide from the uploaded PDF.

IMPORTANT:
Use ONLY information that is actually present in the uploaded PDF.
Do not add information from your own knowledge.
Do not invent chapters, units, topics, examples, advantages, or disadvantages.

The output must be clean plain text because it will be converted directly into a professional PDF.

STRICT FORMATTING RULES:

1. DO NOT use Markdown tables.
2. DO NOT use the | character.
3. DO NOT use Markdown headings such as #, ##, or ###.
4. DO NOT use **bold** or *italic* Markdown.
5. DO NOT use HTML tags.
6. DO NOT use <br>.
7. DO NOT create links.
8. DO NOT write [svg] or localhost links.
9. DO NOT use asterisks for formatting.
10. Use normal numbered headings and bullet points only.
11. Keep the terminology and information from the uploaded PDF.
12. If the PDF does not provide enough information for a section, write:
   "Not explicitly covered in the uploaded PDF."
13. Do not claim that a chapter or unit exists unless it can actually be identified from the uploaded PDF.

Use exactly this structure:

VISIONAI
AI Subject Guide & Question Bank

SUBJECT:
[Subject name if clearly available in the PDF]

MODULE:
[Module name if clearly available in the PDF]

1. INTRODUCTION

Write a clear academic introduction based only on the PDF.

2. IMPORTANT TOPICS

List the important topics using numbered items.

For each topic use this format:

1. Topic Name
   Core Idea:
   Explain the topic using only information from the PDF.

2. Topic Name
   Core Idea:
   Explain the topic using only information from the PDF.

3. DEFINITIONS

List important terms and their definitions.

Term:
Definition:

Term:
Definition:

4. ADVANTAGES

List only advantages that are supported by the PDF.

1. Advantage
   Explanation:

2. Advantage
   Explanation:

5. DISADVANTAGES OR LIMITATIONS

List only disadvantages or limitations that are actually supported by the PDF.

If the PDF does not explicitly discuss disadvantages or limitations, write:

Not explicitly covered in the uploaded PDF.

6. EXAMPLES

List examples that are actually given in the PDF.

1. Example name
   Explanation:

2. Example name
   Explanation:

7. KEY POINTS

List the most important points from the PDF.

1. Key point
2. Key point
3. Key point

8. REVISION NOTES

Provide concise revision notes based only on the PDF.

Topic:
Important points:

Topic:
Important points:

FINAL RULE:

Return ONLY the subject guide.
Do not add comments about how you generated it.
Do not mention missing information unless required by the instructions above.
Do not create Markdown tables.
Do not use special Markdown formatting.
"""
)
                

        if st.session_state.guide:

            st.markdown("---")

            st.subheader("📘 Subject Guide")

            st.write(
                st.session_state.guide
            )

            subject_guide_pdf = create_pdf(
                st.session_state.guide
            )

            st.download_button(
                label="📥 Download Subject Guide PDF",
                data=subject_guide_pdf,
                file_name="Subject_Guide.pdf",
                mime="application/pdf",
                key="subject_guide_download"
            )


# =========================================================
# EXAM QUESTIONS
# =========================================================

elif page == "📝 Exam Questions":

    st.header("📝 Examination Question Generator")

    if not st.session_state.pdf_loaded:

        st.warning("⚠️ Please upload a PDF first.")

    else:

        # =================================================
        # 2 MARK
        # =================================================

        st.subheader("📝 2-Mark Questions")

        if st.button(
            "Generate 2-Mark Questions",
            key="two_mark_button"
        ):

            with st.spinner(
                "Generating 2-mark questions..."
            ):

                st.session_state.two_mark = ask_question(
                    """
Generate 10 important 2-mark questions
from this module.

Rules:

- Generate only questions.
- Do NOT generate answers.
- Number the questions from 1 to 10.
- Use only the uploaded PDF.
"""
                )

        if st.session_state.two_mark:

            st.write(
                st.session_state.two_mark
            )

        st.markdown("---")


        # =================================================
        # 5 MARK
        # =================================================

        st.subheader("📄 5-Mark Questions")

        if st.button(
            "Generate 5-Mark Questions",
            key="five_mark_button"
        ):

            with st.spinner(
                "Generating 5-mark questions..."
            ):

                st.session_state.five_mark = ask_question(
                    """
Generate ONLY 10 important 5-mark
university examination questions.

Rules:

- Generate only questions.
- Do NOT generate answers.
- Number the questions from 1 to 10.
- Questions should be based only on the uploaded PDF.
"""
                )

        if st.session_state.five_mark:

            st.write(
                st.session_state.five_mark
            )

        st.markdown("---")


        # =================================================
        # 10 MARK
        # =================================================

        st.subheader("🎓 10-Mark Questions")

        if st.button(
            "Generate 10-Mark Questions",
            key="ten_mark_button"
        ):

            with st.spinner(
                "Generating 10-mark questions..."
            ):

                st.session_state.ten_mark = ask_question(
                    """
You are an AI Question Paper Generator.

Using ONLY the concepts present
in the uploaded PDF,

generate 10 important university
10-mark examination questions.

Rules:

- Generate descriptive questions.
- Do NOT generate answers.
- Number from 1 to 10.
- Frame questions from the concepts
  explained in the PDF.
- Do not say "I couldn't find..."
"""
                )

        if st.session_state.ten_mark:

            st.write(
                st.session_state.ten_mark
            )

        st.markdown("---")


        # =================================================
        # QUESTION PAPER
        # =================================================

        st.subheader("📄 Question Paper")

        if st.button(
            "Generate Question Paper",
            key="question_paper_button"
        ):

            with st.spinner(
                "Generating Question Paper..."
            ):

                st.session_state.question_paper = ask_question(
                    """
You are an AI University Question Paper Generator.

Using ONLY the uploaded PDF,

Generate a complete university
examination question paper.

Format:

=========================

SECTION A (2 Marks)

Generate 10 questions.

SECTION B (5 Marks)

Generate 5 questions.

SECTION C (10 Marks)

Generate 2 questions.

=========================

Rules:

- Generate ONLY questions.
- Do NOT generate answers.
- Number all questions properly.
- Use only concepts from the uploaded PDF.
- Questions should resemble university exam questions.
"""
                )

        if st.session_state.question_paper:

            st.write(
                st.session_state.question_paper
            )


# =========================================================
# MCQ GENERATOR
# =========================================================

elif page == "🎯 MCQ Generator":

    st.header("🎯 MCQ Generator with Answers")

    if not st.session_state.pdf_loaded:

        st.warning("⚠️ Please upload a PDF first.")

    else:

        if st.button(
            "Generate MCQs",
            key="mcq_button"
        ):

            with st.spinner(
                "🧠 Generating MCQs..."
            ):

                st.session_state.mcq = ask_question(
    """
Generate 20 important multiple-choice questions
from the uploaded PDF.

IMPORTANT:
Do NOT use a Markdown table.
Do NOT use | characters.
Do NOT use a table format.
Do NOT use HTML tags such as <br>.
Do NOT use Markdown bold symbols such as **.

Use EXACTLY the following format for every question:

Question 1:
Write the question here.

A. First option
B. Second option
C. Third option
D. Fourth option

Correct Answer: B

Explanation:
Write one short explanation here.

Question 2:
Write the question here.

A. First option
B. Second option
C. Third option
D. Fourth option

Correct Answer: A

Explanation:
Write one short explanation here.

Continue this exact format until Question 20.

Rules:
- Generate exactly 20 questions.
- Every question must have exactly 4 options.
- Options must be A, B, C and D.
- Give the correct answer after the options.
- Give a short explanation after the correct answer.
- Use ONLY information from the uploaded PDF.
- Do not use outside knowledge.
- Do not create a Markdown table.
- Do not use | characters.
- Do not use <br> tags.
- Do not use ** symbols.
- Keep the questions clear and suitable for university examination preparation.
"""
)


        if st.session_state.mcq:

            st.markdown("---")

            st.subheader("🧠 MCQs")

            st.write(
                st.session_state.mcq
            )


# =========================================================
# CHAPTER-WISE QUESTIONS
# =========================================================

elif page == "📚 Chapter Wise":

    st.header("📚 Chapter-wise Question Generator")

    if not st.session_state.pdf_loaded:

        st.warning("⚠️ Please upload a PDF first.")

    else:

        if st.button(
            "Generate Chapter-wise Questions",
            key="chapter_button"
        ):

            with st.spinner(
                "📚 Generating chapter-wise questions..."
            ):

                st.session_state.chapter_questions = ask_question(
                    """
Analyze the uploaded PDF.

Identify all chapters or units.

For each chapter generate:

- 5 important 2-mark questions
- 3 important 5-mark questions
- 2 important 10-mark questions

Rules:

- Use only the uploaded PDF.
- Do NOT generate answers.
- Separate each chapter clearly.
- Number the questions properly.
"""
                )

        if st.session_state.chapter_questions:

            st.markdown("---")

            st.subheader(
                "📚 Chapter-wise Questions"
            )

            st.write(
                st.session_state.chapter_questions
            )


# =========================================================
# BLOOM'S TAXONOMY
# =========================================================

elif page == "🔬 Bloom's Taxonomy":

    st.header("🔬 Bloom's Taxonomy Question Generator")

    if not st.session_state.pdf_loaded:

        st.warning("⚠️ Please upload a PDF first.")

    else:

        st.write(
            "Generate questions according to the six "
            "levels of Bloom's Taxonomy."
        )

        if st.button(
            "Generate Bloom's Taxonomy Questions",
            key="blooms_button"
        ):

            with st.spinner(
                "🔬 Generating Bloom's Taxonomy Questions..."
            ):

                st.session_state.blooms = ask_question(
                    """
Generate questions based on Bloom's Taxonomy
using ONLY the uploaded PDF.

Generate:

Remember - 5 Questions

Understand - 5 Questions

Apply - 5 Questions

Analyze - 5 Questions

Evaluate - 5 Questions

Create - 5 Questions

Rules:

- Generate only questions.
- Do NOT generate answers.
- Use only the uploaded PDF.
- Clearly separate each Bloom's level.
"""
                )

        if st.session_state.blooms:

            st.markdown("---")

            st.subheader(
                "🔬 Bloom's Taxonomy Questions"
            )

            st.write(
                st.session_state.blooms
            )


# =========================================================
# DOWNLOADS
# =========================================================

elif page == "📥 Downloads":

    st.header("📥 Downloads")

    st.write(
        "Download the study materials generated by VisionAI."
    )


    # =====================================================
    # SUBJECT GUIDE PDF
    # =====================================================

    if st.session_state.guide:

        st.subheader(
            "📘 Subject Guide PDF"
        )

        subject_guide_pdf = create_pdf(
            st.session_state.guide
        )

        st.download_button(
            label="📥 Download Subject Guide PDF",
            data=subject_guide_pdf,
            file_name="Subject_Guide.pdf",
            mime="application/pdf",
            key="download_guide"
        )

    else:

        st.info(
            "Generate a Subject Guide first."
        )


    st.markdown("---")


    # =====================================================
    # QUESTION BANK PDF
    # =====================================================

    st.subheader(
        "📚 Question Bank PDF"
    )

    if st.button(
        "Generate Question Bank PDF",
        key="question_bank_button"
    ):

        question_bank = f"""
AI SUBJECT GUIDE & QUESTION BANK

==================================================

2-MARK QUESTIONS

{st.session_state.two_mark}

==================================================

5-MARK QUESTIONS

{st.session_state.five_mark}

==================================================

10-MARK QUESTIONS

{st.session_state.ten_mark}

==================================================

QUESTION PAPER

{st.session_state.question_paper}

==================================================

CHAPTER-WISE QUESTIONS

{st.session_state.chapter_questions}

==================================================

MCQs

{st.session_state.mcq}

==================================================

BLOOM'S TAXONOMY QUESTIONS

{st.session_state.blooms}

==================================================
"""

        pdf_data = create_pdf(
            question_bank
        )

        st.download_button(
            label="📥 Download Question Bank PDF",
            data=pdf_data,
            file_name="Question_Bank.pdf",
            mime="application/pdf",
            key="download_question_bank"
        )

