# LangChain & LangGraph — Learning Repo

A hands-on path from "never used LangChain" to building real agents with LangGraph.
Every phase is a folder of small, numbered scripts you run in order, a `README.md`
with the concepts, and an `exercises.md` with questions to answer *before* you look ahead.

> Built against **LangChain 1.x** and **LangGraph 1.x** (tested with langchain 1.5, langgraph 1.3).
> Many YouTube tutorials use the *old* API (`LLMChain`, `AgentExecutor`, `create_react_agent`).
> If a tutorial looks different from this repo, that's usually why.

---

## Roadmap

| Phase | Topic | Status |
|------:|-------|--------|
| 1 | [LangChain basics](phase-01-langchain-basics/) — models, messages, tools, structured output, `create_agent` | ✅ written |
| 2 | [LangGraph fundamentals](phase-02-langgraph-fundamentals/) — state, nodes, edges, loops, reducers → Corrective RAG | ✅ written |
| 3 | [Persistence & memory](phase-03-persistence-memory/) — checkpointers, threads, reducers, long-term store | 🟡 in progress |
| 4 | [Human-in-the-loop](phase-04-human-in-the-loop/) — interrupts, approvals, editing state | 🔜 |
| 5 | [Multi-agent systems](phase-05-multi-agent/) — supervisor, handoffs, subgraphs | 🔜 |
| 6 | [Observability & evals](phase-06-langsmith-evals/) — LangSmith tracing, datasets, LLM-as-judge | 🔜 |
| 7 | [Capstone project](phase-07-capstone/) — put it all together | 🔜 |

Tick phases off in [`PROGRESS.md`](PROGRESS.md) as you go.

---

## Setup

```bash
# 1. Create a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
cp .env.example .env               # then open .env and paste your key
```

**Which model?** The default is Google Gemini because it has a free tier
(get a key at https://aistudio.google.com/apikey). To use OpenAI or Anthropic instead,
change `CHAT_MODEL` and `EMBEDDING_MODEL` in `.env` — no code changes needed.
That's LangChain's "swap providers with one string" idea in action.

**Run any script from the repo root:**

```bash
python phase-01-langchain-basics/01_chat_models.py
```

Phase 2 scripts `01`–`05` and `07`, and Phase 3 `01`, need **no API key at all** — they use plain Python
functions so you can see LangGraph's mechanics without paying for tokens.

---

## Repo layout

```
.
├── common/llm.py          # one place that picks your model + embeddings
├── data/ride_ease_docs/   # small fictional help-centre docs used for RAG examples
├── phase-01-.../          # numbered scripts + README (concepts) + exercises.md
├── phase-02-.../
├── phase-03-... → 07      # upcoming phases: concepts, plan, starter questions
└── PROGRESS.md            # your checklist + notes
```

## How to use each phase

1. Read the phase `README.md` (concepts, ~5 min).
2. Run the scripts **in order**. Read the comments — they're the lesson.
3. Answer `exercises.md` in your own words *before* moving on.
   Some questions have worked answers from our sessions; try first, then compare.
4. Break things on purpose. Change a prompt, delete an edge, see what fails.

## Useful references

- Docs: https://docs.langchain.com
- LangChain v1 release notes: https://docs.langchain.com/oss/python/releases/langchain-v1
- LangGraph v1 release notes: https://docs.langchain.com/oss/python/releases/langgraph-v1
- LangChain Academy (free courses): https://academy.langchain.com
