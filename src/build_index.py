import chromadb
from sentence_transformers import SentenceTransformer
from ingest import load_chunks

MODEL_NAME = "all-MiniLM-L6-v2"
DB_PATH = "chroma_db"
COLLECTION = "ncert_geography"

chunks = load_chunks()
print(f"Loaded {len(chunks)} chunks")

model = SentenceTransformer(MODEL_NAME)
embeddings = model.encode(
    [c["text"] for c in chunks], normalize_embeddings=True, show_progress_bar=True
)

client = chromadb.PersistentClient(path=DB_PATH)
try:
    client.delete_collection(COLLECTION)      # rebuild from scratch each run
except Exception:
    pass
collection = client.create_collection(COLLECTION)

collection.add(
    ids=[f"chunk-{i}" for i in range(len(chunks))],
    documents=[c["text"] for c in chunks],
    embeddings=embeddings.tolist(),
    metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks],
)
print(f"Stored {collection.count()} chunks in '{DB_PATH}'")

# quick retrieval test
for question in [
    "What is the Richter scale?",
    "Which earthquake waves cannot pass through liquids?",
    "How were the Himalayas formed?",
]:
    q_emb = model.encode([question], normalize_embeddings=True).tolist()
    res = collection.query(query_embeddings=q_emb, n_results=3)
    print(f"\nQ: {question}")
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        print(f"  [{dist:.3f}] {meta['source']} | page {meta['page']}")
        print(f"          {doc[:150]}...")