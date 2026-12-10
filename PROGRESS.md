# My Progress

Tick a box when you've run the scripts AND answered the exercises in your own words.

- [x] Phase 1 — LangChain basics *(concepts covered in session, 10 Dec 2026)*
- [x] Phase 2 — LangGraph fundamentals / Corrective RAG *(designed in session, 10 Dec 2026)*
- [ ] Phase 3 — Persistence & memory
- [ ] Phase 4 — Human-in-the-loop
- [ ] Phase 5 — Multi-agent systems
- [ ] Phase 6 — Observability & evals
- [ ] Phase 7 — Capstone

## Notes to self

- Old-API warning: `LLMChain`, `AgentExecutor`, `create_react_agent` are legacy. Use `create_agent` and `StateGraph`.
- Loops need two safeguards: **change something** before retrying, and **cap the attempts**.
- Use `>=` for limits, never `==`.
- Default merge = **overwrite**. Reducers (`Annotated[list, operator.add]`, `add_messages`) = **append**. Logs append; decisions overwrite.
- State = the data travelling through the graph, and it only lasts **one run** (until Phase 3's checkpointers).
