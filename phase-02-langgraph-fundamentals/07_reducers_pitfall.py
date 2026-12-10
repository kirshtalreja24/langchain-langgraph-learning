"""
07 — Reducers: overwrite vs append, and the silent bug (no API key needed)

How a node's return value is MERGED into state:
  - Default (no reducer): the new value OVERWRITES the old one.
  - With a reducer, Annotated[list, operator.add]: merge = old + new (APPEND).

Session question (10 Dec 2026): what if someone "improves" CRAG by giving `docs` an
append reducer? Prediction first, then run this file:

  retrieve → [bad1, bad2]
  grade    → returns []           (correctly keeps nothing)
  reducer  → [bad1, bad2] + []  =  [bad1, bad2]   ← the grader's decision is lost
  router   → `if state["docs"]` is True (non-empty list) → generate
  result   → a confident answer built on irrelevant docs. No crash, just a wrong answer.

Rule of thumb:
  overwrite → values that get REPLACED (filtered docs, counters, current_intent)
  append    → LOGS that grow (chat messages, step history)
"""

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


def build(docs_type):
    """Build the same tiny retrieve → grade → route graph with a given type for `docs`."""

    class State(TypedDict):
        docs: docs_type
        answer: str
        steps: Annotated[list[str], operator.add]   # a log: append is CORRECT here

    def retrieve(state):
        return {"docs": ["bad1", "bad2"], "steps": ["retrieve"]}

    def grade(state):
        kept = [d for d in state["docs"] if d.startswith("good")]   # keeps nothing
        print(f"    [grade] returns docs={kept}")
        return {"docs": kept, "steps": ["grade"]}

    def generate(state):
        return {"answer": f"Answer built from {state['docs']}", "steps": ["generate"]}

    def give_up(state):
        return {"answer": "Couldn't find it in the docs.", "steps": ["give_up"]}

    def route(state):
        print(f"    [router] sees docs={state['docs']}")
        return "generate" if state["docs"] else "give_up"

    b = StateGraph(State)
    for name, fn in [("retrieve", retrieve), ("grade", grade),
                     ("generate", generate), ("give_up", give_up)]:
        b.add_node(name, fn)
    b.add_edge(START, "retrieve")
    b.add_edge("retrieve", "grade")
    b.add_conditional_edges("grade", route, ["generate", "give_up"])
    b.add_edge("generate", END)
    b.add_edge("give_up", END)
    return b.compile()


print("1) docs: list[str]   (overwrite, CORRECT)")
out = build(list[str]).invoke({"docs": [], "steps": []})
print(f"    → {out['answer']}\n    steps log: {out['steps']}\n")

print("2) docs: Annotated[list[str], operator.add]   (append, the BUG)")
out = build(Annotated[list[str], operator.add]).invoke({"docs": [], "steps": []})
print(f"    → {out['answer']}   ← hallucination risk!\n    steps log: {out['steps']}")
