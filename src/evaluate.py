import json
import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
DB_PATH = "chroma_db"
COLLECTION = "ncert_geography"
K = 5

CH = {
    1: "geography 11 (1st chapter).pdf",
    2: "geography 11 (2nd chapter).pdf",
    3: "geography 11 (3rd chapter).pdf",
    4: "geography 11 (4th chapter).pdf",
    5: "geography 11 (5th chapter).pdf",
    6: "geography 11 (6th chapter).pdf",
    7: "geography 11 (7th chapter).pdf",
    8: "geography 11 (8th chapter).pdf",
}

with open("eval/questions.json", encoding="utf-8") as f:
    questions = json.load(f)

model = SentenceTransformer(MODEL_NAME)
collection = chromadb.PersistentClient(path=DB_PATH).get_collection(COLLECTION)

hits = {1: 0, 3: 0, 5: 0}
rr_total = 0.0
misses = []

for q in questions:
    emb = model.encode([q["question"]], normalize_embeddings=True).tolist()
    metas = collection.query(query_embeddings=emb, n_results=K)["metadatas"][0]

    rank = None
    for i, m in enumerate(metas, start=1):
        if m["source"] == CH[q["chapter"]] and m["page"] in q["pages"]:
            rank = i
            break

    if rank:
        rr_total += 1 / rank
        for k in hits:
            if rank <= k:
                hits[k] += 1
    else:
        misses.append((q, metas))

n = len(questions)
print(f"Questions: {n}")
print(f"Hit@1: {hits[1]}/{n} = {hits[1]/n:.0%}")
print(f"Hit@3: {hits[3]}/{n} = {hits[3]/n:.0%}")
print(f"Hit@5: {hits[5]}/{n} = {hits[5]/n:.0%}")
print(f"MRR:   {rr_total/n:.2f}")

if misses:
    print(f"\nMissed in top {K}:")
    for q, metas in misses:
        print(f"\n- {q['question']}  (expected chapter {q['chapter']}, page {q['pages']})")
        for m in metas[:3]:
            print(f"    got: {m['source']} | page {m['page']}")