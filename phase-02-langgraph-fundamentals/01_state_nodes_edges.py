"""
01 — State, nodes, edges (no API key needed)

A straight-line graph:  START → clean → count_words → shout → END

Watch two things:
  1. Each node returns ONLY the keys it changed, e.g. {"word_count": 7}.
  2. LangGraph merges that into the shared state before the next node runs.
"""

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


# 1) STATE: the shape of the shared dictionary
class TextState(TypedDict):
    text: str
    word_count: int
    loud: str


# 2) NODES: plain functions. state in → partial update out
def clean(state: TextState):
    print("  [clean] sees:", state)
    return {"text": state["text"].strip().lower()}


def count_words(state: TextState):
    print("  [count_words] sees:", state)
    return {"word_count": len(state["text"].split())}


def shout(state: TextState):
    print("  [shout] sees:", state)
    return {"loud": state["text"].upper() + "!!!"}


# 3) EDGES: wire it up
builder = StateGraph(TextState)
builder.add_node("clean", clean)
builder.add_node("count_words", count_words)
builder.add_node("shout", shout)

builder.add_edge(START, "clean")
builder.add_edge("clean", "count_words")
builder.add_edge("count_words", "shout")
builder.add_edge("shout", END)

graph = builder.compile()

# Every compiled graph can describe itself. Paste this into https://mermaid.live to see it.
print("MERMAID DIAGRAM:\n" + graph.get_graph().draw_mermaid())

print("RUN:")
final = graph.invoke({"text": "   LangGraph Is Just Functions And Arrows   "})
print("\nFINAL STATE:", final)

# stream_mode="updates" shows exactly what each node returned (the partial updates)
print("\nSTREAMED UPDATES:")
for update in graph.stream({"text": "hello graph"}, stream_mode="updates"):
    print(" ", update)
