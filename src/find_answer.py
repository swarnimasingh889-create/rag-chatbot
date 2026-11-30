import sys
from rag import retrieve, label

question = " ".join(sys.argv[1:]) or input("Question: ")
for i, h in enumerate(retrieve(question, k=5), start=1):
    print(f"[{i}] {label(h)} | PDF page {h['page']} | distance {h['distance']:.2f}")
    print("    " + h["text"][:220] + "...\n")
    