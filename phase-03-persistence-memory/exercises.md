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

**Q6. Monday in thread `kirsh-1`: "Always reply in Roman Urdu." Tuesday in a new thread `kirsh-2`. Does the bot remember?**

<details><summary>Answer (yours: "fresh chat, because the thread ID is different")</summary>

Right. The checkpointer loads empty state for `kirsh-2`. Thread memory is **short-term**: one conversation.
For facts that follow a user everywhere, use the **Store** (long-term memory). See `02_long_term_store.py`.
</details>

**Q7. Why is the Store keyed by `user_id` and not `thread_id`?**

<details><summary>Answer (yours: "thread_id changes every chat, user_id stays the same")</summary>

Right. Keyed by thread, Tuesday would look under `("users", "kirsh-2")`, find nothing, and reply in English.
**Rule:** key a memory by whatever should *share* it: thread → one chat, user → one person, team → a whole team.
</details>

## Short-term vs long-term

| | Checkpointer | Store |
|---|---|---|
| Keyed by | `thread_id` (config) | a namespace you choose, e.g. `("users", user_id)` (from `context`) |
| Holds | the whole graph state | specific facts you choose to save |
| Saved | automatically, every step | only when a node calls `runtime.store.put()` |
| Lifetime | one conversation | across all conversations |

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
- [ ] In `02`, change the namespace to use the thread instead of the user (pass thread_id into `Context`). Confirm Tuesday forgets.
- [ ] In `02`, add a second remembered fact (e.g. "my home is DHA Phase 6") and use it in a later thread.
- [ ] Replace `InMemorySaver` with `SqliteSaver` (`pip install langgraph-checkpoint-sqlite`), restart Python, and check the memory survived.
