"""
04 — Fix 1: change the input before retrying (no API key needed)

  START → retrieve → grade ──docs OK──→ generate → END
             ↑          │
             │        fail
             │          ↓
             └── rewrite_query

Badly worded questions now recover: "money back" is rewritten to "refund".

BUT run the second test: a question the knowledge base simply can't answer.
The rewriter produces NEW wording every time, so:
  - it still loops forever, and
  - a "visited questions" check wouldn't catch it either, because no wording repeats.
    (This was the idea we tried in the session; the printout below shows why it fails.)
"""

from typing import TypedDict

from fake_rag import fake_grade, fake_retrieve, fake_rewrite
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph


class RAGState(TypedDict):
    question: str
    docs: list[str]
    answer: str
    visited: list[str]      # the "visited questions" idea, kept here to show its limit


def retrieve(state: RAGState):
    docs = fake_retrieve(state["question"])
    print(f"  [retrieve] '{state['question']}'")
    return {"docs": docs, "visited": state.get("visited", []) + [state["question"]]}


def grade(state: RAGState):
    kept = [d for d in state["docs"] if fake_grade(d, state["question"])]
    print(f"  [grade] kept {len(kept)}/{len(state['docs'])}")
    return {"docs": kept}


def rewrite_query(state: RAGState):
    new_q = fake_rewrite(state["question"], attempt=len(state["visited"]))
    already_seen = new_q in state["visited"]
    print(f"  [rewrite_query] → '{new_q}'   (seen before? {already_seen})")
    return {"question": new_q}


def generate(state: RAGState):
    return {"answer": f"Based on the docs: {state['docs'][0]}"}


def route_after_grade(state: RAGState) -> str:
    return "generate" if state["docs"] else "rewrite_query"


builder = StateGraph(RAGState)
builder.add_node("retrieve", retrieve)
builder.add_node("grade", grade)
builder.add_node("rewrite_query", rewrite_query)
builder.add_node("generate", generate)
builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "grade")
builder.add_conditional_edges("grade", route_after_grade, ["generate", "rewrite_query"])
builder.add_edge("rewrite_query", "retrieve")
builder.add_edge("generate", END)
graph = builder.compile()

print("TEST 1: badly worded but answerable")
out = graph.invoke({"question": "How long for money back on my card?", "visited": []})
print("  →", out["answer"])

print("\nTEST 2: not in the knowledge base at all")
try:
    graph.invoke({"question": "Does RideEase operate in Dubai?", "visited": []},
                 config={"recursion_limit": 12})
except GraphRecursionError:
    print("\n  💥 Still loops. Every rewrite is new wording, so 'seen before?' is never True.")
    print("  We need to count HOW MANY times we tried, not WHICH questions. → 05")
