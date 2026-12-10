# Phase 7 — Capstone 🔜

Pick one project and use everything from Phases 1–6: a custom graph, memory, human approval,
(optionally) multiple agents, and an eval suite that proves it works.

## Options

### A. Urdu / Roman-Urdu support agent for a ride-hailing app
Extends the RideEase work. CRAG over a bigger help centre, multi-turn memory, a refund tool
that requires human approval, and an eval set with English, Urdu and Roman-Urdu questions.
*Stretch:* add a voice front end (speech-to-text → graph → text-to-speech).

### B. Agentic RAG over real Pakistani documents
For example, traffic rules, university course outlines or a public policy PDF. Hybrid search (BM25 + vectors),
a reranker, CRAG with a web-search fallback, citations in every answer, and Ragas or LangSmith evals.

### C. Multi-agent research assistant
Planner → parallel researchers → writer → critic loop with a revision cap (Phase 2's lesson again),
human approval of the outline, and tracing throughout.

### D. MCP-powered agent
Build an MCP server that exposes your own tools or data, then connect a LangGraph agent to it
using `langchain-mcp-adapters`.

## Definition of done

- [ ] Runs end to end from a clean clone with `pip install -r requirements.txt`
- [ ] At least one conditional loop with a cap
- [ ] Memory across turns
- [ ] At least one action gated by human approval
- [ ] An eval dataset (≥ 20 cases) with scores in the README
- [ ] A README explaining the graph, with a diagram
