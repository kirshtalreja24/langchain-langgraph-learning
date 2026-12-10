"""
02 — Long-term memory with the Store (no API key needed)

Short-term (checkpointer): keyed by thread_id. One conversation. Saved automatically.
Long-term  (Store):        keyed by a NAMESPACE you choose, e.g. ("users", user_id).
                           Shared across ALL of that user's threads. Saved only when YOU call store.put().

Session notes (10 Dec 2026):
  Q: Monday in thread kirsh-1: "Always reply in Roman Urdu." Tuesday in thread kirsh-2.
     Does the bot remember?
  A: Not with a checkpointer alone. kirsh-2 is a fresh thread, so it loads empty state.
  Q: Why key the Store by user_id, not thread_id?
  A: thread_id changes every conversation; user_id stays the same. Keyed by thread_id,
     Tuesday would look under ("users", "kirsh-2"), find nothing, and reply in English.
  Rule: key a memory by whatever should SHARE it (thread → one chat, user → one person).
"""

from dataclasses import dataclass
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.runtime import Runtime
from langgraph.store.memory import InMemoryStore


@dataclass
class Context:
    """Per-call info that is NOT part of the state: who is calling."""
    user_id: str


class ChatState(TypedDict):
    messages: Annotated[list, add_messages]


def chatbot(state: ChatState, runtime: Runtime[Context]):
    ns = ("users", runtime.context.user_id)            # ← try changing this to the thread (see task below)
    text = state["messages"][-1].content.lower()

    if "roman urdu" in text:
        runtime.store.put(ns, "language", {"value": "Roman Urdu"})     # save a long-term fact
        return {"messages": [AIMessage("Theek hai! I'll reply in Roman Urdu from now on.")]}

    pref = runtime.store.get(ns, "language")                          # read it back
    lang = pref.value["value"] if pref else "English"
    history = len(state["messages"])
    # A real bot would put f"Reply in {lang}" into the system prompt before calling the model.
    return {"messages": [AIMessage(f"[{lang}] reply  (this thread has {history} message(s) so far)")]}


builder = StateGraph(ChatState, context_schema=Context)
builder.add_node("chatbot", chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)

store = InMemoryStore()
graph = builder.compile(checkpointer=InMemorySaver(), store=store)


def chat(thread_id, user_id, text):
    out = graph.invoke({"messages": [HumanMessage(text)]},
                       {"configurable": {"thread_id": thread_id}},   # which conversation
                       context=Context(user_id=user_id))             # which user
    print(f"  thread={thread_id:8} user={user_id:6} {text!r:32} → {out['messages'][-1].content}")


print("Monday")
chat("kirsh-1", "kirsh", "Always reply to me in Roman Urdu")
chat("kirsh-1", "kirsh", "What's the base fare?")

print("\nTuesday: NEW thread, same user")
chat("kirsh-2", "kirsh", "How much for 10 km?")      # fresh thread history, but the preference survives

print("\nMomna: different user")
chat("momna-1", "momna", "How much for 10 km?")      # her namespace is empty → English

print("\nWhat's in the Store:")
for item in store.search(("users", "kirsh")):
    print(f"  ('users', 'kirsh') / {item.key} = {item.value}")
