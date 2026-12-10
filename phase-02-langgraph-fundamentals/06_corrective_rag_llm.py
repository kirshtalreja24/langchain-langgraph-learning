"""
06 — Corrective RAG with a real LLM and embeddings (needs your API key in .env)

Same graph as 05_attempts_counter.py. Only the INSIDES of the nodes change:
  retrieve       → real vector search over data/ride_ease_docs/
  grade          → an LLM with structured output decides relevant yes/no (phase-01/04)
  rewrite_query  → an LLM rephrases the search query
  generate       → an LLM answers using only the kept docs

That's the point: the graph is your app's *logic*. The models are swappable parts.
"""

import sys
from pathlib import Path
from typing import TypedDict

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common.llm import get_embeddings, get_model, load_ride_ease_docs
from langchain_core.vectorstores import InMemoryVectorStore
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

MAX_ATTEMPTS = 3

# ---------- the swappable parts ----------
store = InMemoryVectorStore.from_documents(load_ride_ease_docs(), embedding=get_embeddings())
retriever = store.as_retriever(search_kwargs={"k": 2})
llm = get_model(temperature=0)


class Relevance(BaseModel):
    relevant: bool = Field(description="True only if the document helps answer the question")


grader_llm = llm.with_structured_output(Relevance)


# ---------- the graph (same shape as 05) ----------
class RAGState(TypedDict):
    question: str
    docs: list[str]
    answer: str
    attempts: int


def retrieve(state: RAGState):
    hits = retriever.invoke(state["question"])
    print(f"  [retrieve] '{state['question']}' → {[h.metadata['source'] for h in hits]}")
    return {"docs": [h.page_content for h in hits]}


def grade(state: RAGState):
    kept = []
    for doc in state["docs"]:
        verdict = grader_llm.invoke(
            f"Question: {state['question']}\n\nDocument:\n{doc}\n\n"
            "Does this document contain information that helps answer the question?"
        )
        if verdict.relevant:
            kept.append(doc)
    attempts = state["attempts"] + 1
    print(f"  [grade] attempt {attempts}: kept {len(kept)}/{len(state['docs'])}")
    return {"docs": kept, "attempts": attempts}


def rewrite_query(state: RAGState):
    new_q = llm.invoke(
        f"This search query returned irrelevant documents from a ride-hailing help centre: "
        f"'{state['question']}'. Rewrite it to be clearer and more specific, using words a "
        f"help-centre article would use. Return ONLY the new query."
    ).content.strip()
    print(f"  [rewrite_query] → '{new_q}'")
    return {"question": new_q}


def generate(state: RAGState):
    context = "\n\n".join(state["docs"])
    answer = llm.invoke(
        "Answer the question using ONLY this context. Be brief.\n\n"
        f"Context:\n{context}\n\nQuestion: {state['question']}"
    ).content
    return {"answer": answer}


def give_up(state: RAGState):
    return {"answer": "Sorry, I couldn't find this in the RideEase documents."}


def route_after_grade(state: RAGState) -> str:
    if state["docs"]:
        return "generate"
    if state["attempts"] >= MAX_ATTEMPTS:
        return "give_up"
    return "rewrite_query"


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

if __name__ == "__main__":
    for q in [
        "What's the fee if I cancel after 5 minutes?",
        "bhai paisay wapis kab tak aate hain card pe?",   # Roman Urdu: when do card refunds arrive?
        "Does RideEase have a loyalty points programme?",  # not in the docs
    ]:
        print(f"\nQ: {q}")
        out = graph.invoke({"question": q, "attempts": 0})
        print(f"  → {out['answer']}")
