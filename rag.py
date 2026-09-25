from dotenv import load_dotenv
from groq import Groq
import os

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma


# ==========================================
# Load environment variables
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")


# ==========================================
# Groq Client
# ==========================================

client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-120b"


# ==========================================
# Retriever
# Initially no PDF is loaded
# ==========================================

retriever = None


# ==========================================
# Load Uploaded PDF
# ==========================================

def load_pdf(pdf_path):

    global retriever

    print("\n==============================")
    print("Loading Uploaded PDF...")
    print("==============================")

    # Load PDF
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    print("PDF Loaded Successfully!")
    print("Total Pages:", len(documents))


    # ======================================
    # Split PDF into chunks
    # ======================================

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )

    chunks = text_splitter.split_documents(documents)

    print("Split into", len(chunks), "chunks")


    # ======================================
    # Load Embedding Model
    # ======================================

    print("Loading Embeddings...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("Embeddings Loaded Successfully!")


    # ======================================
    # Create Chroma Database
    # ======================================

    print("Creating Chroma Database...")

    # No persistent directory.
    # This creates a fresh database for
    # the currently uploaded PDF.

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    print("Chroma Database Ready!")


    # ======================================
    # Create Retriever
    # ======================================

    retriever = vectorstore.as_retriever(
        search_kwargs={"k": 10}
    )

    print("Retriever Ready!")
    print("==============================")
    print("Uploaded PDF Ready!")
    print("==============================\n")


# ==========================================
# Ask Question
# ==========================================

def ask_question(question):

    global retriever

    # Check whether PDF has been uploaded
    if retriever is None:
        return "Please upload a PDF before asking questions."


    print("\nSearching uploaded PDF...")

    # Retrieve relevant chunks
    docs = retriever.invoke(question)

    print("Retrieved", len(docs), "chunks.")


    # Combine retrieved text
    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )


    # ======================================
    # Prompt Selection
    # ======================================

    question_lower = question.lower()


    # Special prompt for generated materials
    if (
        "question paper" in question_lower
        or "2-mark" in question_lower
        or "5-mark" in question_lower
        or "10-mark" in question_lower
        or "subject guide" in question_lower
    ):

        system_prompt = """
You are an AI University Study Assistant.

Use ONLY the information and concepts available
in the uploaded PDF.

If the user asks you to generate:

- Subject Guide
- 2-Mark Questions
- 5-Mark Questions
- 10-Mark Questions
- Question Paper

generate the requested content using the concepts
found in the uploaded PDF.

Do not use outside knowledge.

Do not say:
"I couldn't find that information in the uploaded PDF."

Generate clear, useful and well-structured content.
"""


    # Normal question answering
    else:

        system_prompt = """
You are an AI Subject Guide Assistant.

Answer the user's question using ONLY the
provided PDF context.

Rules:

- Use only information from the PDF.
- Do not invent information.
- Do not use outside knowledge.
- Give clear and simple English.
- Use bullet points when appropriate.

If the answer cannot be found in the PDF context,
reply exactly:

I couldn't find that information in the uploaded PDF.
"""


    # ======================================
    # Groq Request
    # ======================================

    print("Using Groq model:", MODEL_NAME)
    print("Actual model being sent:", MODEL_NAME)


    response = client.chat.completions.create(

        model=MODEL_NAME,

        messages=[

            {
                "role": "system",
                "content": system_prompt
            },

            {
                "role": "user",
                "content": f"""
Context from uploaded PDF:

{context}


User Question:

{question}
"""
            }

        ]
    )


    # Return answer
    return response.choices[0].message.content