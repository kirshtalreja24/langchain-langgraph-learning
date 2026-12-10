"""
05 — Fix 2: cap the attempts (no API key needed). This is YOUR solution from the session.

  START → retrieve → grade ──docs OK──→ generate → END
             ↑          │
             │          ├──attempts ≥ 3──→ give_up → END
             │          │
             └── rewrite_query ←──else

Your answer: increment in `grade`, and stop when attempts hit 3.
Two refinements we added:
  - `>=` instead of `==`, so a skipped value can't cause an infinite loop.
  - route to a `give_up` node instead of END, so the user still gets a reply.
Order matters in the router: check for good docs FIRST, so a success on the
3rd attempt still generates an answer.
"""

from typing import TypedDict

from fake_rag import fake_grade, fake_retrieve, fake_rewrite
from langgraph.graph import END, START, StateGraph

MAX_ATTEMPTS = 3


class RAGState(TypedDict):
    question: str
    docs: list[str]
    answer: str
    attempts: int           # ← the new field


def retrieve(state: RAGState):
    print(f"  [retrieve] '{state['question']}'")
    return {"docs": fake_retrieve(state["question"])}


def grade(state: RAGState):
    kept = [d for d in state["docs"] if fake_grade(d, state["question"])]
    attempts = state["attempts"] + 1                        # ← your idea
    print(f"  [grade] attempt {attempts}: kept {len(kept)}/{len(state['docs'])}")
    return {"docs": kept, "attempts": attempts}


def rewrite_query(state: RAGState):
    new_q = fake_rewrite(state["question"], attempt=state["attempts"])
    print(f"  [rewrite_query] → '{new_q}'")
    return {"question": new_q}


def generate(state: RAGState):
    return {"answer": f"Based on the docs: {state['docs'][0]}"}


def give_up(state: RAGState):
    return {"answer": "Sorry, I couldn't find this in the RideEase documents."}


def route_after_grade(state: RAGState) -> str:
    if state["docs"]:                                       # 1. success wins
        return "generate"
    if state["attempts"] >= MAX_ATTEMPTS:                   # 2. your idea (with >=)
        return "give_up"
    return "rewrite_query"                                  # 3. otherwise, try again


builder = StateGraph(RAGState)
for name, fn in [("retrieve", retrieve), ("grade", grade), ("rewrite_query", rewrite_query),
                 ("generate", generate), ("give_up", give_up)]:
    builder.add_node(name, fn)

builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "grade")
builder.add_conditional_edges("grade", route_after_grade, ["generate", "rewrite_query", "give_up"])
builder.add_edge("rewrite_query", "retrieve")
builder.add_edge("generate", END)
builder.add_edge("give_up", END)
graph = builder.compile()

tests = [
    "What is the cancellation fee?",           # works first time
    "How long for money back on my card?",     # works after one rewrite
    "Does RideEase operate in Dubai?",         # not in the docs → gives up cleanly
]
for q in tests:
    print(f"\nQ: {q}")
    out = graph.invoke({"question": q, "attempts": 0})       # counter starts at 0
    print(f"  → {out['answer']}  (attempts used: {out['attempts']})")
