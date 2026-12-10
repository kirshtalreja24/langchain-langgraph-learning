# Phase 6 — Observability & Evals 🔜

## The problem

When an agent gives a wrong answer, *which step* went wrong: retrieval, grading, rewriting or generation?
And when you change a prompt, how do you know you didn't break something else?
This is what separates demos from production systems.

## Concepts

| Concept | One-line idea |
|--------|----------------|
| **Tracing** | LangSmith records every node, model call, tool call, token count and latency. Set two env vars and it's on. |
| **Datasets** | A fixed set of questions with expected answers, used as your test suite. |
| **Evaluators** | Code checks (exact match, contains) and **LLM-as-judge** (correctness, faithfulness). |
| **RAG metrics** | Retrieval relevance, groundedness or faithfulness, answer relevance (also see Ragas). |
| **Regression testing** | Run the dataset before and after every change and compare. |
| **Alternatives** | Langfuse and Arize Phoenix (open source, self-hostable). |

## Planned scripts

- `01_tracing.py` — turn on LangSmith and read a CRAG trace
- `02_build_dataset.py` — 20 RideEase questions with reference answers (including out-of-scope ones)
- `03_evaluators.py` — correctness + "did it correctly give up?" evaluators
- `04_compare_experiments.py` — `MAX_ATTEMPTS=1` vs `3`, or two different grader prompts

## Starter questions

1. For the CRAG bot, what's a good answer to an out-of-scope question? How would you test for it automatically?
2. An LLM judge grades another LLM. What could go wrong, and how would you check the judge?
