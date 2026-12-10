# Phase 4 — Human-in-the-Loop 🔜

## The problem

Some actions shouldn't happen without a person saying yes: issuing a refund, sending an email,
cancelling a ride. The agent should **pause**, show what it's about to do, and wait.

## Concepts

| Concept | One-line idea |
|--------|----------------|
| **`interrupt()`** | Called inside a node, it pauses the graph and hands a payload to the human. |
| **`Command(resume=...)`** | Continues the paused graph with the human's answer. |
| **Why Phase 3 comes first** | Pausing only works with a checkpointer: the state must be saved while you wait. |
| **Approve / edit / reject** | Three common patterns for reviewing a tool call. |
| **`HumanInTheLoopMiddleware`** | The `create_agent` shortcut: require approval for specific tools. |
| **Other middleware** | `SummarizationMiddleware` (long chats), `PIIMiddleware` (redaction), custom hooks. |

## Planned scripts

- `01_interrupt_basics.py` — pause, inspect, resume
- `02_approve_tool_calls.py` — approve or reject a refund before it runs
- `03_edit_state.py` — a human corrects the agent's draft before it continues
- `04_middleware_hitl.py` — the same thing in 5 lines with `create_agent` middleware
- `05_custom_middleware.py` — write your own hook (e.g. log every model call)

## Starter questions

1. Why can't a graph pause and wait for a human **without** saving its state somewhere?
2. Which RideEase actions should require approval, and which are safe to automate?
3. If a human rejects a tool call, what should the agent do next?
