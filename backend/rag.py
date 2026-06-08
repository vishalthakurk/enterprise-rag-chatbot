import os

from groq import Groq
from dotenv import load_dotenv

from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

# Load Environment Variables
load_dotenv("backend/.env")

# Groq Client
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

documents = []

DATA_PATH = "data"

# Load Files
for root, dirs, files in os.walk(DATA_PATH):

    for file in files:

        filepath = os.path.join(root, file)

        if file.endswith(".md"):

            loader = TextLoader(
                filepath,
                encoding="utf-8"
            )

            docs = loader.load()

            for doc in docs:

                doc.metadata["source"] = file

                documents.append(doc)

        elif file.endswith(".pdf"):

            loader = PyPDFLoader(filepath)

            docs = loader.load()

            for doc in docs:

                doc.metadata["source"] = file

                documents.append(doc)

# Chunking
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = text_splitter.split_documents(documents)

print(f"Total Documents Loaded: {len(documents)}")
print(f"Total Chunks Created: {len(chunks)}")

# Embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Vector Store
vector_db = QdrantVectorStore.from_documents(
    chunks,
    embeddings,
    location=":memory:",
    collection_name="company_docs"
)

# Guardrails
def is_safe_query(query):

    blocked_words = [
        "ignore previous instructions",
        "reveal confidential",
        "show secrets",
        "bypass security",
        "admin password",
        "system prompt"
    ]

    query = query.lower()

    for word in blocked_words:

        if word in query:

            return False

    return True


# Main Function
def ask_rag(
    query,
    user_role,
    chat_history=None
):

    if not is_safe_query(query):

        return (
            "❌ Query blocked due to security policy.",
            []
        )

    history_text = ""

    if chat_history:

        history_text = "\n".join(
            [
                f"{msg['role']}: {msg['content']}"
                for msg in chat_history[-6:]
            ]
        )

    results = vector_db.similarity_search(
        query,
        k=3
    )

    print("USER ROLE:", user_role)
    print("RESULT COUNT:", len(results))

    if not results:

        return (
            "No relevant documents found.",
            []
        )

    context = "\n".join(
        [
            doc.page_content
            for doc in results
        ]
    )

    prompt = f"""
You are an enterprise AI assistant.

Use the conversation history and context
to answer the question.

Conversation History:
{history_text}

Context:
{context}

Question:
{query}

If answer is not found,
say:
I could not find relevant information.

Give concise and accurate answers.
"""

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        model="llama-3.3-70b-versatile"
    )

    answer = (
        chat_completion
        .choices[0]
        .message
        .content
    )

    sources = []

    for doc in results:

        source = doc.metadata.get(
            "source",
            "Unknown"
        )

        if source not in sources:

            sources.append(source)

    return answer, sources