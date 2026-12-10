"""
01 — Checkpointer + thread_id + reducer = conversation memory (no API key needed)

Memory needs THREE pieces working together:
  checkpointer  → saves state after every step         (missing: nothing persists)
  thread_id     → chooses WHICH saved state to load    (missing: no separate users)
  add_messages  → appends new messages to saved ones   (missing: each call wipes history)

The "model" here is a fake Python function, so you can see the mechanism for free.
Like a real LLM, it knows NOTHING except the messages it's given: it never sees thread_id.

Session notes (10 Dec 2026):
  Q: How does the model know whether Kirsh or Momna is asking "What's my name?"
  A: It doesn't. LangGraph uses thread_id to LOAD that user's saved messages, and the
     model reads the name from those messages. thread_id picks the history; the history
     tells the model who it's talking to.
"""

import re
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


def fake_model(messages) -> AIMessage:
    """Answers 'What's my name?' ONLY if a name appears somewhere in the messages it's given."""
    print(f"      model receives {len(messages)} message(s): {[m.content for m in messages]}")
    last = messages[-1].content.lower()
    if "my name" in last:
        for m in messages:
            found = re.search(r"i'm (\w+)", m.content, re.IGNORECASE)
            if found and m.type == "human":
                return AIMessage(f"Your name is {found.group(1)}.")
        return AIMessage("I don't know your name.")
    return AIMessage("Nice to meet you!")


def build(messages_type, checkpointer):
    class ChatState(TypedDict):
        messages: messages_type

    def chatbot(state: ChatState):
        return {"messages": [fake_model(state["messages"])]}

    b = StateGraph(ChatState)
    b.add_node("chatbot", chatbot)
    b.add_edge(START, "chatbot")
    b.add_edge("chatbot", END)
    return b.compile(checkpointer=checkpointer)


def chat(graph, thread_id, text):
    config = {"configurable": {"thread_id": thread_id}}
    out = graph.invoke({"messages": [HumanMessage(text)]}, config)   # send ONLY the new message
    print(f"   [{thread_id}] {text!r:22} → {out['messages'][-1].content}")


print("A) checkpointer + thread_id + add_messages  (all three pieces)")
graph = build(Annotated[list, add_messages], InMemorySaver())
chat(graph, "kirsh", "Hi, I'm Kirsh")
chat(graph, "momna", "Hi, I'm Momna")
chat(graph, "kirsh", "What's my name?")
chat(graph, "momna", "What's my name?")

print("\nB) NO reducer: the checkpointer saves history, then the merge overwrites it")
graph = build(list, InMemorySaver())
chat(graph, "kirsh", "Hi, I'm Kirsh")
chat(graph, "kirsh", "What's my name?")

print("\nC) NO checkpointer: nothing survives between calls")
graph = build(Annotated[list, add_messages], checkpointer=None)
graph.invoke({"messages": [HumanMessage("Hi, I'm Kirsh")]})
print("   (second call, fresh state)")
out = graph.invoke({"messages": [HumanMessage("What's my name?")]})
print(f"   → {out['messages'][-1].content}")

print("\nD) Peek inside the checkpointer: the saved state for one thread")
graph = build(Annotated[list, add_messages], InMemorySaver())
chat(graph, "kirsh", "Hi, I'm Kirsh")
snapshot = graph.get_state({"configurable": {"thread_id": "kirsh"}})
print(f"   saved messages for 'kirsh': {[m.content for m in snapshot.values['messages']]}")
