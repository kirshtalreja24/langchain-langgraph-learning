"""
06 — create_agent: the agent loop, automated

Compare with 03_tools.py: everything inside that for-loop is now one function call.
And because create_agent is built on LangGraph, it's actually a graph
with a "model" node and a "tools" node. You'll build graphs yourself in Phase 2.

This agent has two tools: a fare calculator and a search over the RideEase docs.
The MODEL decides which tool(s) to use. That decision-making is what makes it an "agent".
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common.llm import get_embeddings, get_model, load_ride_ease_docs
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore

store = InMemoryVectorStore.from_documents(load_ride_ease_docs(), embedding=get_embeddings())


@tool
def search_policies(query: str) -> str:
    """Search RideEase help-centre documents (fares, cancellations, payments, safety)."""
    hits = store.similarity_search(query, k=2)
    return "\n\n".join(f"[{h.metadata['source']}]\n{h.page_content}" for h in hits)


@tool
def get_fare(city: str, km: float, car_type: str = "mini") -> str:
    """Calculate a RideEase fare in PKR. car_type is 'mini' or 'ac'."""
    per_km = 75 if car_type == "ac" else 55
    return f"{int(150 + per_km * km)} PKR ({car_type}, {km} km, {city})"


agent = create_agent(
    model=get_model(temperature=0),
    tools=[search_policies, get_fare],
    system_prompt=(
        "You are RideEase's support assistant. Use search_policies for policy questions "
        "and get_fare for prices. If the docs don't cover something, say so."
    ),
)

question = "How much is a 10 km AC ride, and what happens if I cancel after 3 minutes?"

# stream_mode="updates" shows each step as the graph runs: watch the loop happen
for update in agent.stream({"messages": [{"role": "user", "content": question}]},
                           stream_mode="updates"):
    for node_name, data in update.items():
        last = data["messages"][-1]
        if getattr(last, "tool_calls", None):
            print(f"[{node_name}] wants tools: {[(c['name'], c['args']) for c in last.tool_calls]}")
        else:
            print(f"[{node_name}] {last.type}: {str(last.content)[:300]}\n")
