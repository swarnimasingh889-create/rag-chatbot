import json
import time
from rag import answer

REFUSAL_MARKER = "find this in the provided chapters"

OUT_OF_SCOPE = [
    "What is the capital of France?",
    "Who is the prime minister of India?",
    "Who won the 2011 cricket world cup?",
    "How do I bake a chocolate cake?",
    "What causes the monsoon in India?",
    "What is the Coriolis force?",
    "How are ocean currents formed?",
    "What is a metamorphic rock?",
    "What are the main types of soil in India?",
    "What is a tropical cyclone?",
    "What are the types of rainfall?",
    "What is the structure of moon?",
    "What is square?",
    "What is population?",
    "What causes tides?",
    "What is El Niño?",
    "What are the types of clouds?",
   
]

with open("eval/questions.json", encoding="utf-8") as f:
    IN_SCOPE = [q["question"] for q in json.load(f)][::3] # every 3rd question = 10
    IN_SCOPE += [


        "Why do plates move?",
        "What causes earthquakes?",
        "What is exfoliation?",
        "What is a glacier?",
         "How is the Ganga river system formed?",
]


def run(questions, expect_refusal):
    correct = 0
    for q in questions:
        text, hits = answer(q)
        refused = REFUSAL_MARKER in text
        ok = refused == expect_refusal
        correct += ok
        print(f"{'OK ' if ok else 'BAD'} | {'refused ' if refused else 'answered'} | "
              f"d={hits[0]['distance']:.2f} | {q}")
        time.sleep(2)          # stay under the free-tier rate limit
    return correct


print("--- Out of scope (should refuse) ---")
refused_ok = run(OUT_OF_SCOPE, expect_refusal=True)
print("\n--- In scope (should answer) ---")
answered_ok = run(IN_SCOPE, expect_refusal=False)

print(f"\nCorrectly refused:  {refused_ok}/{len(OUT_OF_SCOPE)}")
print(f"Correctly answered: {answered_ok}/{len(IN_SCOPE)}")