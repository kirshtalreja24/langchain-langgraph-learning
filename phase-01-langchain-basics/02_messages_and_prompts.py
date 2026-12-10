"""
02 — Messages and prompt templates

Key idea: a conversation is just a LIST of typed messages.
  SystemMessage  → instructions / persona
  HumanMessage   → what the user said
  AIMessage      → what the model said
  ToolMessage    → a tool's result being sent back (see 03_tools.py)

The model has NO memory. "Memory" = you sending the earlier messages again every time.
(Phase 3 shows how LangGraph does this for you.)
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common.llm import get_model
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

model = get_model(temperature=0)

# 1) A multi-turn conversation, built by hand
history = [
    SystemMessage("You are a concise tutor. Answer in at most two sentences."),
    HumanMessage("My name is Kirsh. What is an embedding?"),
]
reply = model.invoke(history)
print("TURN 1:", reply.content)

history.append(reply)                                   # keep the AI's answer...
history.append(HumanMessage("What's my name?"))         # ...then ask a follow-up
print("TURN 2:", model.invoke(history).content)         # it knows, because we re-sent history

# Experiment: remove the history and ask again. It won't know your name.
print("NO HISTORY:", model.invoke("What's my name?").content)

# 2) Dict-style messages work too (handy when data comes from JSON / a frontend)
print(model.invoke([{"role": "user", "content": "Say hi in Urdu."}]).content)

# 3) Prompt templates: reusable prompts with {variables}
prompt = ChatPromptTemplate.from_messages([
    ("system", "You explain {topic} to a {level} student in 3 bullet points."),
    ("human", "{question}"),
])
filled = prompt.invoke({
    "topic": "vector databases",
    "level": "second-year CS",
    "question": "Why not just use SQL LIKE queries?",
})
print("\nFILLED PROMPT MESSAGES:", filled.to_messages())

# 4) LCEL pipe syntax: prompt | model  (you'll see this in many tutorials)
chain = prompt | model
print("\nCHAIN OUTPUT:\n", chain.invoke({
    "topic": "tokenization", "level": "beginner", "question": "What is a token?",
}).content)
