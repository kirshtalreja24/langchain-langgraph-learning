# Phase 1 — Exercises

Answer in your own words before peeking at the hints. Write your answers right here.

## Concept checks

1. What problem does LangChain solve that a raw API call doesn't?
   **My answer:**

2. A model "remembers" your name in `02_messages_and_prompts.py`. Where is that memory actually stored?
   **My answer:**

3. In `03_tools.py`, who actually *executes* `get_fare`: the model or your code? What does the model produce instead?
   **My answer:**

4. Why does the quality of a tool's **docstring** matter so much?
   **My answer:**

5. What's the difference between `03_tools.py` and `06_create_agent.py`, in one sentence?
   **My answer:**

## Hands-on tasks

- [ ] **Swap providers.** Change `CHAT_MODEL` in `.env` and rerun `01_chat_models.py`. What changed, and what didn't?
- [ ] **Break a tool.** Change `get_fare`'s docstring to something vague like `"Does stuff."` and rerun `03_tools.py`. Does the model still call it correctly?
- [ ] **Remove the safety cap.** In `03_tools.py`, what could go wrong if the `for step in range(5)` were `while True`?
- [ ] **New field.** Add `pickup_time: str | None` to `RideRequest` in `04_structured_output.py` and test it with "pick me up at 6pm".
- [ ] **Out-of-scope RAG.** In `05_rag_basics.py`, ask "Does RideEase operate in Dubai?". What does the retriever return? Is that a problem?
- [ ] **Add a tool.** Give the agent in `06_create_agent.py` a third tool, `estimate_eta(km: float)` (assume 25 km/h in traffic). Ask a question that needs all three tools.

## Bridge question to Phase 2 (we discussed this)

> `create_agent` always has the same fixed shape: model → tools → model, until done.
> In a RAG system, what's a step or decision you'd want that this fixed loop can't express?

**Answer from our session:** when the retrieved documents are irrelevant, they should be
discarded and the system should go find better ones. The improvement: the **system** should
judge relevance itself (an LLM "grader"), not wait for the user to notice. That flow has a
decision and a loop in it, which is exactly what LangGraph is for. → Phase 2.
