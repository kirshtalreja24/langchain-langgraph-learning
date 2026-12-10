# Phase 1 — LangChain Basics

## Why LangChain exists

Calling an LLM API directly is easy. A real app also needs to switch between providers,
give the model tools, retrieve documents, parse output and keep conversations going.
Without a library you rewrite that glue code for every project. LangChain provides it as
**standard building blocks**, plus a ready-made agent.

```
┌───────────────────────────────────────────────┐
│  LangChain  →  building blocks + ready agent  │   "give me an agent, fast"
│               (models, tools, retrievers,     │
│                create_agent, middleware)      │
├───────────────────────────────────────────────┤
│  LangGraph  →  the runtime underneath         │   "I'll design the flow myself"
│               (state, nodes, edges, loops,    │
│                checkpoints, interrupts)       │
└───────────────────────────────────────────────┘
```

Since v1, `create_agent` is itself built on LangGraph. Start with LangChain, and drop
down to LangGraph when you need a custom flow (Phase 2).

## The building blocks

| # | Block | What it is | Script |
|---|-------|-----------|--------|
| 1 | **Chat models** | Same `.invoke()` / `.stream()` interface for every provider. Switch by changing one string. | `01_chat_models.py` |
| 2 | **Messages & prompts** | A conversation is a list of typed messages: `SystemMessage`, `HumanMessage`, `AIMessage`, `ToolMessage`. Prompt templates fill in variables. | `02_messages_and_prompts.py` |
| 3 | **Tools** | `@tool` turns a Python function into something the model can call. The docstring becomes the description and the type hints become the schema. | `03_tools.py` |
| 4 | **Structured output** | Give a Pydantic class and get back a validated object instead of free text. | `04_structured_output.py` |
| 5 | **RAG pieces** | Loaders → splitters → embeddings → vector store → retriever. | `05_rag_basics.py` |
| 6 | **Agents** | `create_agent(model, tools, system_prompt)` runs the agent loop for you. | `06_create_agent.py` |
| 7 | **Middleware** | Hooks before and after model calls, such as summarisation, PII redaction and human approval. *(Covered in Phase 4.)* | — |

## The agent loop (the most important idea)

```
user question → MODEL decides → wants a tool? ──yes──→ run tool → result back to MODEL ─┐
                     ↑                                                                   │
                     └───────────────────────────────────────────────────────────────────┘
                                    no → final answer
```

`03_tools.py` makes you run this loop **by hand** once, so you can see exactly what
`create_agent` automates in `06_create_agent.py`.

## Old API warning

If a tutorial uses `LLMChain`, `AgentExecutor`, `initialize_agent` or
`langgraph.prebuilt.create_react_agent`, it's pre-v1. The pipe syntax
`prompt | model | parser` (LCEL) still works and you'll see it in places, but agents now centre on
`create_agent`.

## Run order

```bash
python phase-01-langchain-basics/01_chat_models.py
python phase-01-langchain-basics/02_messages_and_prompts.py
python phase-01-langchain-basics/03_tools.py
python phase-01-langchain-basics/04_structured_output.py
python phase-01-langchain-basics/05_rag_basics.py
python phase-01-langchain-basics/06_create_agent.py
```

Then answer [`exercises.md`](exercises.md).
