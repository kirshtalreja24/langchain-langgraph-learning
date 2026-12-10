"""
01 — Chat models

Key idea: every provider (OpenAI, Gemini, Claude, local Ollama...) gets the SAME interface.
  model.invoke(...)  → one complete reply
  model.stream(...)  → the reply arriving piece by piece

Try this: change CHAT_MODEL in .env to another provider and run again — no code changes.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))  # lets us import common/
from common.llm import get_model

model = get_model(temperature=0)  # temperature=0 → more deterministic answers

# 1) invoke: send a plain string, get back an AIMessage object
reply = model.invoke("In one sentence, what is LangChain?")
print("TYPE:", type(reply).__name__)  # AIMessage
print("TEXT:", reply.content)

# The reply is more than text. Metadata tells you token usage (= cost).
print("USAGE:", reply.usage_metadata)

# 2) stream: same call, but chunks arrive as they're generated (what chat UIs use)
print("\nSTREAMING:")
for chunk in model.stream("Count from 1 to 5, one number per line."):
    print(chunk.content, end="", flush=True)
print()

# 3) batch: several independent inputs at once (runs them in parallel)
answers = model.batch(["Capital of Pakistan?", "Capital of Japan?"])
for a in answers:
    print("BATCH:", a.content)
