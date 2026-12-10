"""
02 — Conditional edges: making decisions (no API key needed)

A support router:
                    ┌─→ fare_desk ─────┐
  START → classify ─┼─→ policy_desk ───┼─→ END
                    └─→ human_agent ───┘

The routing function reads the state and returns the NAME of the next node.
Here classify uses keywords; in a real app it would be an LLM with structured output
(see phase-01/04_structured_output.py).
"""

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class SupportState(TypedDict):
    message: str
    category: str
    reply: str


def classify(state: SupportState):
    text = state["message"].lower()
    if any(w in text for w in ["price", "fare", "cost", "how much"]):
        category = "fare"
    elif any(w in text for w in ["cancel", "refund", "policy", "payment"]):
        category = "policy"
    else:
        category = "other"
    return {"category": category}


def fare_desk(state: SupportState):
    return {"reply": "Fare desk: a 10 km Mini ride is about 700 PKR."}


def policy_desk(state: SupportState):
    return {"reply": "Policy desk: free cancellation within 2 minutes."}


def human_agent(state: SupportState):
    return {"reply": "Connecting you to a human agent..."}


# The ROUTER. Its return values must match node names.
# The Literal type hint is optional, but it documents the possible routes.
def route(state: SupportState) -> Literal["fare_desk", "policy_desk", "human_agent"]:
    return {"fare": "fare_desk", "policy": "policy_desk"}.get(state["category"], "human_agent")


builder = StateGraph(SupportState)
builder.add_node("classify", classify)
builder.add_node("fare_desk", fare_desk)
builder.add_node("policy_desk", policy_desk)
builder.add_node("human_agent", human_agent)

builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route, ["fare_desk", "policy_desk", "human_agent"])
for desk in ["fare_desk", "policy_desk", "human_agent"]:
    builder.add_edge(desk, END)

graph = builder.compile()

for msg in ["How much for a 10km ride?", "Can I cancel my booking?", "My driver was rude"]:
    out = graph.invoke({"message": msg})
    print(f"{msg!r:35} → category={out['category']:7} → {out['reply']}")
