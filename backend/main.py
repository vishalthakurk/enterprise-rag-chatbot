from fastapi import FastAPI
from pydantic import BaseModel

from backend.rag import ask_rag

app = FastAPI(
    title="Enterprise RAG Chatbot API"
)

class QueryRequest(BaseModel):
    query: str
    role: str

@app.get("/")
def home():

    return {
        "message": "Enterprise RAG Chatbot API Running"
    }

@app.post("/chat")
def chat(request: QueryRequest):

    answer, sources = ask_rag(
        request.query,
        request.role,
        []
    )

    return {
        "answer": answer,
        "sources": sources
    }