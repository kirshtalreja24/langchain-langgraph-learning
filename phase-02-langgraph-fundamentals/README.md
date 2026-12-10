# Phase 2 — LangGraph Fundamentals → Corrective RAG

## Why LangGraph?

`create_agent` always has the same shape: model → tools → model, until done. Real systems
need **custom flows**: check a result, then go back, branch, or give up. LangGraph lets you
draw that flow yourself.

## The four concepts

| Concept | What it is | In code |
|--------|-------------|---------|
| **State** | A shared dictionary every step reads and updates. The graph's memory *during a run*. | `class MyState(TypedDict): ...` |
| **Nodes** | Plain Python functions. Each receives the state and returns **only the fields it changed**. LangGraph merges them in. | `builder.add_node("name", fn)` |
| **Edges** | Fixed arrows: "after A, always go to B". | `builder.add_edge("a", "b")` |
| **Conditional edges** | A routing function reads the state and returns the *name* of the next node. Decisions, and loops, happen here. | `builder.add_conditional_edges("a", route_fn, [...])` |

The recipe is always: **define state → write nodes → connect them → `compile()` → `invoke()`.**

`create_agent` from Phase 1 is one of these graphs, prebuilt with a `model` node and a `tools` node.

## What we'll build: Corrective RAG (CRAG)

Plain RAG trusts whatever the retriever returns. CRAG **grades** the documents and recovers when they're bad.

```
START → retrieve → grade ──docs OK──→ generate → END
           ↑          │
           │          ├──attempts ≥ 3──→ give_up → END
           │          │
           └── rewrite_query ←──else
```

### How we got here (our session, 10 Dec 2026)

1. **First version:** if grading fails, go back to `retrieve`.
   → **Bug:** retrieval is deterministic. The same question gives the same embedding, the same docs and the same failed grade, **forever**.
   LangGraph stops it with a `GraphRecursionError` after `recursion_limit` steps. That's a crash, not a fix.
2. **Fix 1: change the input before retrying.** Add a `rewrite_query` node that rephrases the question.
3. **Idea tried: a "visited questions" check.** Good instinct (using state as memory), but the rewriter
   produces *new wording every time*, so nothing ever counts as "visited" and it can still loop forever.
4. **Fix 2: count attempts instead of remembering questions.** Add `attempts: int` to the state,
   increment it in `grade`, and in the router: docs OK → `generate`; `attempts >= 3` → `give_up`; else → `rewrite_query`.
   - Use `>=` not `==` (safer if the counter ever skips a value).
   - Route to a `give_up` node, not straight to `END`, so the user still gets an answer.

**Lesson:** every loop needs two safeguards: **change something** before retrying, and **cap the attempts**.

### How state merges: reducers

A node returns only the fields it changed. LangGraph merges them into the state:

| Field | Merge rule | Use for |
|------|-----------|---------|
| `docs: list[str]` | **overwrite** (default) | values that get replaced: filtered docs, counters, current intent |
| `steps: Annotated[list[str], operator.add]` | **append** (old + new) | logs that grow: chat messages, step history |

Choosing the wrong reducer doesn't crash. It quietly breaks logic: with an append reducer on
`docs`, CRAG's grader can never remove a bad doc, and the bot answers from irrelevant context.
See `07_reducers_pitfall.py`.

## Run order

Scripts `01`–`05` need **no API key**. They use plain Python stand-ins for the LLM so you can
watch the graph mechanics (including the infinite loop) for free.

```bash
python phase-02-langgraph-fundamentals/01_state_nodes_edges.py     # linear graph, state merging
python phase-02-langgraph-fundamentals/02_conditional_edges.py     # branching
python phase-02-langgraph-fundamentals/03_loop_bug.py              # the infinite loop, on purpose
python phase-02-langgraph-fundamentals/04_rewrite_query.py         # fix 1, and why it's not enough
python phase-02-langgraph-fundamentals/05_attempts_counter.py      # fix 2: your solution
python phase-02-langgraph-fundamentals/06_corrective_rag_llm.py    # the real thing, with an LLM + embeddings
python phase-02-langgraph-fundamentals/07_reducers_pitfall.py      # overwrite vs append, and the silent bug
```

Then answer [`exercises.md`](exercises.md).
