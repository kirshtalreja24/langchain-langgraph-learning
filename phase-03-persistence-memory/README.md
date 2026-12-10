# Phase 3 — Persistence & Memory 🔜 (next session)

## The problem

Every graph so far forgets everything once `invoke()` returns. Ask the CRAG bot a follow-up like
"and what about AC cars?" and it has no idea what "and" refers to.

## Concepts we'll cover

| Concept | One-line idea |
|--------|----------------|
| **Checkpointer** | Saves the state after every node. `InMemorySaver` for learning; SQLite or Postgres for real apps. |
| **Thread** | A conversation ID (`config={"configurable": {"thread_id": "kirsh-1"}}`). Same thread = same memory. |
| **Reducers** | How a node's update is *merged* into state. Default = overwrite. `Annotated[list, add_messages]` = append. |
| **Short-term vs long-term memory** | Thread memory (this conversation) vs a **Store** shared across threads (e.g. "user prefers Urdu"). |
| **Time travel** | `get_state_history()`: inspect, replay or fork from any past checkpoint. Great for debugging. |

## Planned scripts

- `01_reducers.py` — overwrite vs append, and why chat history needs `add_messages`
- `02_checkpointer_threads.py` — the same graph remembering across `invoke` calls, and two threads staying separate
- `03_chatbot_with_memory.py` — a small multi-turn chatbot in LangGraph
- `04_long_term_store.py` — remembering user facts across conversations
- `05_time_travel.py` — inspecting and rewinding state history
- `06_crag_with_memory.py` — upgrade Phase 2's CRAG to handle follow-up questions

## Starter questions (think before the session)

1. In Phase 2, a node returned `{"docs": kept}` and the old `docs` were **replaced**. For a chat history, why would replacing be wrong?
2. If two users talk to the same compiled graph at the same time, how should the graph keep their conversations apart?
3. What's something a ride-hailing assistant should remember **within one chat** but forget afterwards? And something it should remember **forever**?
