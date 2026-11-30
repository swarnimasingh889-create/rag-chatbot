from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.rag import answer, label

app = FastAPI(title="NCERT Geography RAG")


class Ask(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.get("/")
def home():
    return FileResponse("app/index.html")


@app.post("/ask")
def ask(body: Ask):
    text, hits = answer(body.question.strip())
    return {
        "answer": text,
        "sources": [
            {"n": i, "source": label(h), "distance": round(h["distance"], 2), "text": h["text"]}
            for i, h in enumerate(hits, start=1)
        ],
    }