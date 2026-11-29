import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.environ["GROQ_API_KEY"])

print("Models available to your key:")
for m in client.models.list().data:
    print("  ", m.id)

model = os.environ.get("GROQ_MODEL")
if model:
    reply = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": "In one sentence, what is plate tectonics?"}],
    )
    print("\nTest answer:", reply.choices[0].message.content)
else:
    print("\nSet GROQ_MODEL in .env to test an answer.")