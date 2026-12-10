# Phase 5 — Multi-Agent Systems 🔜

## The problem

One agent with 20 tools and a giant prompt gets confused. Splitting the work between
specialists, each with a few tools and a focused prompt, is often more reliable.

## Concepts

| Concept | One-line idea |
|--------|----------------|
| **Subgraphs** | A compiled graph used as a node inside another graph. Lets you build in modules. |
| **Supervisor pattern** | One "manager" agent routes work to specialist agents and combines their results. |
| **Handoffs** | Agents pass control directly to each other with `Command(goto=...)`. |
| **Parallelism (`Send`)** | Fan out to many workers at once (map-reduce), e.g. grade 10 docs in parallel. |
| **Agents as tools** | Wrap an agent as a tool that another agent can call. |
| **When NOT to go multi-agent** | More agents = more cost, latency and failure points. Start simple. |

## Planned scripts

- `01_subgraphs.py` — reuse Phase 2's CRAG graph as a node
- `02_parallel_send.py` — parallel document grading with `Send`
- `03_supervisor.py` — supervisor + fare agent + policy agent + safety agent
- `04_handoffs.py` — agents passing control to each other
- `05_research_team.py` — planner → researcher → writer → critic

## Starter questions

1. In Phase 2, `grade` checks documents one by one. How could the graph grade them all at the same time?
2. What's the risk of letting two agents hand control back and forth freely? (Hint: Phase 2's lesson.)
3. When is one agent with 3 tools better than 3 agents with 1 tool each?
