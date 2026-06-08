import os

from groq import Groq
from dotenv import load_dotenv

from langchain_community.document_loaders import TextLoader
from langchain_core.documents import Document

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

from qdrant_client.http.models import Filter, FieldCondition, MatchValue


# Load .env file
load_dotenv()

# Load Groq API Key
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

documents = []

DATA_PATH = "data"

# Traverse all folders
for root, dirs, files in os.walk(DATA_PATH):

    for file in files:

        filepath = os.path.join(root, file)

        # Markdown files
        if file.endswith(".md"):

            loader = TextLoader(filepath, encoding="utf-8")

            docs = loader.load()

            for doc in docs:

                department = os.path.basename(root)

                doc.metadata = {
                    "source": file,
                    "department": department
                }

                documents.append(doc)


# Split documents into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = text_splitter.split_documents(documents)


# Embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# Create Vector DB
vector_db = QdrantVectorStore.from_documents(
    chunks,
    embeddings,
    location=":memory:",
    collection_name="company_docs"
)


# Test Query
query = query = "maternity leave"

user_role = "general"


results = vector_db.similarity_search(
    query,
    k=2
)


print("\nSEARCH RESULT:\n")


if results:

    print(results[0].page_content)

    print("\nMETADATA:\n")

    print(results[0].metadata)

    # Context
    context = "\n".join([doc.page_content for doc in results])

    # Prompt
    prompt = f"""
You are an enterprise AI assistant.

Answer the user's question using only the provided context.

Context:
{context}

Question:
{query}
"""

    # AI Response
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        model="llama-3.3-70b-versatile"
    )

    print("\nAI RESPONSE:\n")

    print(chat_completion.choices[0].message.content)

else:

    print("No matching documents found")