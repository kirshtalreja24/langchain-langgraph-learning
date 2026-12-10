# Phase 2 — Exercises

## Questions from our session (with worked answers)

Try answering again *without* looking, then compare.

**Q1. The first CRAG graph sends a failed grade straight back to `retrieve` with the same question. What happens at runtime?**

<details><summary>Answer</summary>

It loops forever. Retrieval is deterministic: the same question gives the same embedding, the same docs and the same failed grade.
LangGraph's safety net raises `GraphRecursionError` after `recursion_limit` steps. That's a crash, not a fix.
See `03_loop_bug.py`.
</details>

**Q2. What do you change so a retry has a chance of succeeding?**

<details><summary>Answer</summary>

Change the input. Add a `rewrite_query` node between `grade` and `retrieve` that rephrases the question. See `04_rewrite_query.py`.
</details>

**Q3. Rewriting can still fail forever (the answer may not be in the docs). Would a "visited questions" list in the state fix it?**

<details><summary>Answer</summary>

Good instinct (state is the graph's memory), but no. The rewriter produces *new wording every time*, so nothing ever
counts as "visited". Count **how many** attempts were made, not **which** questions. The second test in `04_rewrite_query.py` shows this.
</details>

**Q4. Design the attempt cap: what field, which node updates it, and how does the router change?**

<details><summary>Answer (yours: "grade, and if attempts == 3 return END")</summary>

- Field: `attempts: int` in `RAGState`, starting at 0.
- Updated in `grade`. It runs exactly once per attempt, so it's a valid place.
- Router: docs OK → `generate`; `attempts >= 3` → `give_up`; else → `rewrite_query`.
- Refinements: `>=` not `==`; route to a `give_up` node (not `END`) so the user gets a reply; check docs first so a 3rd-attempt success still answers.

See `05_attempts_counter.py`.
</details>

**Q5. State is `{"question": "refund time?", "docs": [d1, d2], "attempts": 1}`. A node returns `{"docs": [d3]}`. Do you get `[d3]` or `[d1, d2, d3]`?**

<details><summary>Answer (this one trips most people up)</summary>

`[d3]`. The default merge **overwrites**. Untouched fields (`question`, `attempts`) stay as they are.
CRAG's `grade` depends on this: `{"docs": kept}` only filters because it replaces the old list.
</details>

**Q6. Someone gives `docs` an append reducer: `Annotated[list[str], operator.add]`. Retrieval returns `[bad1, bad2]` and `grade` keeps nothing. What happens?**

<details><summary>Answer</summary>

`[bad1, bad2] + [] = [bad1, bad2]`. The grader's decision is lost. The router only checks
`if state["docs"]` (is it non-empty?), so it goes to **generate** and answers confidently from irrelevant docs.
It doesn't crash; it just gives a wrong answer, which makes it worse than the infinite loop. Run `07_reducers_pitfall.py`.
</details>

**Q7. A chatbot state has `messages` and `current_intent`. Which needs a reducer?**

<details><summary>Answer</summary>

- `messages` → reducer (`add_messages`): every turn adds to the conversation and history must survive.
- `current_intent` → overwrite: only the latest intent matters; appending gives `["book_ride", "refund", ...]` with no clear "current".
</details>

## New concept checks

1. A node returns `{"attempts": 2}`, but the state also has `question` and `docs`. What happens to those two fields?
   **My answer:**

2. What's the difference between `add_edge` and `add_conditional_edges`?
   **My answer:**

3. Between `04` and `06`, the graph wiring is identical. What changed, and why is that a useful property?
   **My answer:**

4. In `06`, `rewrite_query` overwrites `question`. So `generate` answers the *rewritten* query, not what the user actually asked. Why could that be a problem?
   **My answer:**

## Hands-on tasks

- [ ] Paste the Mermaid output of `01` into https://mermaid.live and look at the graph.
- [ ] In `03`, raise `recursion_limit` to 20. How many retrieve/grade pairs print now? Work out the relationship.
- [ ] In `05`, move the `attempts + 1` from `grade` into `rewrite_query`. Does the cap still work? Is it still 3 attempts?
- [ ] Fix Q4 above: add an `original_question` field so `generate` answers the user's real question while `retrieve` uses the rewritten one.
- [ ] In `06`, add a **web-search fallback** node instead of `give_up` (stub it with a function that returns a fake result first).
- [ ] Draw the `create_agent` graph from Phase 1 in the same box-and-arrow style. Which edge is conditional?
