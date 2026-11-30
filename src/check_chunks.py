import re
from collections import Counter
from ingest import load_chunks

chunks = load_chunks()
print("Total chunks:", len(chunks))
for name, n in sorted(Counter(c["source"] for c in chunks).items()):
    print(f"  {name}: {n}")

# capitals followed by a number near the start of a chunk usually means a leftover header
pattern = re.compile(r"[A-Z]{3,}(?: [A-Z]{2,})* ?\d{1,3}\b")
print("\nChunks that may still contain a running header:")
found = 0
for i, c in enumerate(chunks):
    if pattern.search(c["text"][:80]):
        found += 1
        print(f"  chunk {i} | {c['source']} | page {c['page']} | {c['text'][:70]!r}")
print("Found:", found)