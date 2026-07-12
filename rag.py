from dotenv import load_dotenv
from groq import Groq
import os

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

# Load environment variables
load_dotenv()

# Groq API Key
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

print("Initializing RAG System...")

# ==========================
# Load PDF
# ==========================
loader = PyPDFLoader("./dbms module1.pdf")
documents = loader.load()

print("PDF Loaded Successfully!")
print(f"Total Pages: {len(documents)}")

# ==========================
# Split PDF into chunks
# ==========================
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

chunks = text_splitter.split_documents(documents)

print(f"Split into {len(chunks)} chunks")

# ==========================
# Load Embedding Model
# ==========================
print("Loading Embeddings...")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

print("Embeddings Loaded Successfully!")

# ==========================
# Create Chroma Database
# ==========================
print("Creating Chroma Database...")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./chroma_db"
)

print("Chroma Database Ready!")

# ==========================
# Create Retriever
# ==========================
retriever = vectorstore.as_retriever(
    search_kwargs={"k": 10}
)

print("Retriever Ready!")


# ==================================================
# Function used by Streamlit
# ==================================================
def ask_question(question):

    print("\nSearching PDF...")

    docs = retriever.invoke(question)

    print(f"Retrieved {len(docs)} chunks.\n")

    print("========== RETRIEVED CHUNKS ==========\n")

    for i, doc in enumerate(docs):
        print(f"\n------ Chunk {i+1} ------\n")
        print(doc.page_content)

    print("\n======================================\n")

    context = "\n\n".join([doc.page_content for doc in docs])
    #sending request to groq

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": """
You are an AI Subject Guide.

Answer ONLY using the provided PDF context.

Instructions:
- Give clear and complete answers.
- Use simple English.
- Use bullet points when appropriate.
- Do not make up information.

If the answer is not available in the context, reply exactly:

I couldn't find that information in the uploaded PDF.
"""
            },
            {
                "role": "user",
                "content": f"""
Context:

{context}

Question:

{question}
"""
            }
        ]
    )

    return response.choices[0].message.content