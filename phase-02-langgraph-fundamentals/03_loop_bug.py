"""
03 — The infinite-loop bug, on purpose (no API key needed)

This is the FIRST design from our session:

  START → retrieve → grade ──docs OK──→ generate → END
             ↑          │
             └───fail───┘

Question to predict BEFORE running: the question is worded badly ("money back"),
so the grader rejects the docs. What happens on the second, third, fourth retry?

Answer: retrieval is deterministic. The same question gives the same docs and the same
failed grade, so it loops forever. LangGraph's safety net stops it after `recursion_limit`
steps and raises GraphRecursionError. That's a crash, not a fix.
"""

from typing import TypedDict

from fake_rag import fake_grade, fake_retrieve
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph


class RAGState(TypedDict):
    question: str
    docs: list[str]
    answer: str


def retrieve(state: RAGState):
    docs = fake_retrieve(state["question"])
    print(f"  [retrieve] '{state['question']}' → {[d[:30] + '...' for d in docs]}")
    return {"docs": docs}


def grade(state: RAGState):
    kept = [d for d in state["docs"] if fake_grade(d, state["question"])]
    print(f"  [grade] kept {len(kept)}/{len(state['docs'])}")
    return {"docs": kept}


def generate(state: RAGState):
    return {"answer": f"Based on the docs: {state['docs'][0]}"}


def route_after_grade(state: RAGState) -> str:
    return "generate" if state["docs"] else "retrieve"     # ← the bug: same input again


builder = StateGraph(RAGState)
builder.add_node("retrieve", retrieve)
builder.add_node("grade", grade)
builder.add_node("generate", generate)
builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "grade")
builder.add_conditional_edges("grade", route_after_grade, ["generate", "retrieve"])
builder.add_edge("generate", END)
graph = builder.compile()

print("GOOD QUESTION (works first time):")
print("  →", graph.invoke({"question": "What is the cancellation fee?"})["answer"])

print("\nBADLY WORDED QUESTION (loops):")
try:
    # recursion_limit = max number of steps before LangGraph gives up.
    # Set low here so the output stays readable.
    graph.invoke({"question": "How long for money back on my card?"},
                 config={"recursion_limit": 8})
except GraphRecursionError:
    print("\n  💥 GraphRecursionError: hit the recursion limit.")
    print("  Same question → same docs → same failed grade → forever.")
