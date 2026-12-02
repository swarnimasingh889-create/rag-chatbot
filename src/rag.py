import os
import chromadb
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer

load_dotenv()

EMBED_MODEL = "all-MiniLM-L6-v2"
DB_PATH = "chroma_db"
COLLECTION = "ncert_geography"
TOP_K = 4
MAX_DISTANCE = 1.3   # a first guess; tune it using the distances you see

# printed textbook page = PDF page + offset (add a line for each new chapter)
PAGE_OFFSET = {
    "geography 11 (1st chapter).pdf": 0,
    "geography 11 (2nd chapter).pdf": 11,
    "geography 11 (3rd chapter).pdf": 17,
    "geography 11 (4th chapter).pdf": 26,
    "geography 11 (5th chapter).pdf": 35,
    "geography 11 (6th chapter).pdf": 46,
    "geography 11 (7th chapter).pdf": 62,
    "geography 11 (8th chapter).pdf": 66,
}

SYSTEM_PROMPT = """You are a study assistant for NCERT Class 11 Geography.
Answer the student's question using ONLY the numbered context passages provided.

Rules:
- Answer only if the passages directly answer the question being asked. If they only mention the topic in passing, or use the same word in a different sense, reply exactly: "I couldn't find this in the provided chapters." Do not use outside knowledge.
- Every statement in your answer must be stated in a passage you cite. Do not combine passages to say something none of them says.
- Cite the passages you used with their numbers in square brackets, like [1] or [2][3].
- Write clearly and simply, as if helping a student revise for an exam.
- Passages may contain stray figure captions or headings. Ignore them."""

embedder = SentenceTransformer(EMBED_MODEL)
collection = chromadb.PersistentClient(path=DB_PATH).get_collection(COLLECTION)
llm = Groq(api_key=os.environ["GROQ_API_KEY"])
LLM_MODEL = os.environ["GROQ_MODEL"]


def retrieve(question, k=TOP_K):
    emb = embedder.encode([question], normalize_embeddings=True).tolist()
    res = collection.query(query_embeddings=emb, n_results=k)
    return [
        {"text": d, "source": m["source"], "page": m["page"], "distance": dist}
        for d, m, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ]


def textbook_page(hit):
    return hit["page"] + PAGE_OFFSET.get(hit["source"], 0)


def label(hit):
    return f"{hit['source'].replace('.pdf', '')}, page {textbook_page(hit)}"


def build_context(hits):
    return "\n\n".join(
        f"[{i}] ({label(h)})\n{h['text']}" for i, h in enumerate(hits, start=1)
    )


def answer(question):
    hits = retrieve(question)
    if hits[0]["distance"] > MAX_DISTANCE:
        return "I couldn't find this in the provided chapters.", hits
    user_msg = f"Context passages:\n\n{build_context(hits)}\n\nQuestion: {question}"
    reply = llm.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.2,

    text = reply.choices[0].message.content
    text = text.replace("【", "[").replace("】", "]")
    return text, hits    
    )
    return reply.choices[0].message.content, hits


if __name__ == "__main__":
    print("NCERT Geography assistant. Type 'quit' to exit.")
    while True:
        q = input("\nQuestion: ").strip()
        if not q:
            continue
        if q.lower() in ("quit", "exit"):
            break
        text, hits = answer(q)
        print("\n" + text)
        print("\nRetrieved passages:")
        for i, h in enumerate(hits, start=1):
            print(f"  [{i}] {label(h)} | distance {h['distance']:.2f}")