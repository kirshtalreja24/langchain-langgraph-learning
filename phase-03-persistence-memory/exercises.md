# Phase 3 — Exercises

## Questions from our session (with worked answers)

**Q1. Two users talk to the same compiled graph at the same time. How should it keep their conversations apart?**

<details><summary>Answer (yours: "a separate memory state for each of them")</summary>

Right. LangGraph does it with two pieces: a **checkpointer** (where state is saved after every step)
and a **`thread_id`** in the config (which saved state to load). Same compiled graph, separate saved state per thread.
</details>

**Q2. Does the model receive the `thread_id`?**

<details><summary>Answer</summary>

No. Only LangGraph uses it, as a lookup key. The model only ever sees the **messages** in the state.
</details>

**Q3. Then how does the model know whether Kirsh or Momna is asking "What's my name?"**

<details><summary>Answer</summary>

It doesn't know anything by itself. LangGraph uses `thread_id` to **load that user's saved messages**, merges in the
new message, and the model reads "Hi, I'm Kirsh" from that history. The thread ID picks the history; the history
tells the model who it's talking to.
</details>

**Q4. `messages: list` has no reducer. On Kirsh's second call, what does the model receive?**

<details><summary>Answer</summary>

Saved `["Hi, I'm Kirsh", "Hello Kirsh!"]` + new `["What's my name?"]` with **overwrite** → `["What's my name?"]`.
The history is gone, so the model says it doesn't know. The checkpointer saved everything, and the missing reducer threw it away.
</details>

**Q5. Same call, but with `messages: Annotated[list, add_messages]`?**

<details><summary>Answer (yours: "saved + new")</summary>

`["Hi, I'm Kirsh", "Hello Kirsh!", "What's my name?"]`. The model answers "Kirsh".
</details>

## The three pieces of conversation memory

| Piece | Job | If it's missing |
|---|---|---|
| Checkpointer | saves state after every step | nothing persists between calls |
| `thread_id` | chooses which saved state to load | users share one conversation, or nobody gets one |
| `add_messages` | appends new messages to saved ones | each call wipes the history |

`01_checkpointer_threads.py` runs all three failure cases.

## Hands-on tasks

- [ ] In `01`, call Kirsh's thread a third time with "What did I say first?" How would you make the fake model answer it?
- [ ] Use `graph.get_state(config)` after several turns and print every saved message.
- [ ] Try `graph.get_state_history(config)`. How many checkpoints exist after 2 turns? Why that many?
- [ ] Replace `InMemorySaver` with `SqliteSaver` (`pip install langgraph-checkpoint-sqlite`), restart Python, and check the memory survived.
