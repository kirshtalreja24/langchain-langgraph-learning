"""
05 — RAG with LangChain building blocks

You already know RAG conceptually. This shows the LangChain piece for each step:

  Documents → TextSplitter → Embeddings → VectorStore → Retriever → prompt + model

Each piece is swappable: InMemoryVectorStore → Chroma / Qdrant / pgvector later,
with the rest of the code unchanged.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common.llm import get_embeddings, get_model, load_ride_ease_docs
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1) Load
docs = load_ride_ease_docs()
print(f"Loaded {len(docs)} documents")

# 2) Split into chunks (small docs here, so chunks are small too)
splitter = RecursiveCharacterTextSplitter(chunk_size=250, chunk_overlap=30)
chunks = splitter.split_documents(docs)
print(f"Split into {len(chunks)} chunks")

# 3 + 4) Embed and store
store = InMemoryVectorStore.from_documents(chunks, embedding=get_embeddings())

# 5) A retriever is the vector store behind a standard .invoke(query) interface
retriever = store.as_retriever(search_kwargs={"k": 3})

question = "Will I be charged if I cancel after 5 minutes?"
hits = retriever.invoke(question)
print("\nRETRIEVED:")
for h in hits:
    print(f" - [{h.metadata['source']}] {h.page_content[:80]}...")

# 6) Generate an answer grounded in the retrieved chunks
context = "\n\n".join(h.page_content for h in hits)
model = get_model(temperature=0)
answer = model.invoke(
    "Answer using ONLY the context. If the answer isn't there, say you don't know.\n\n"
    f"Context:\n{context}\n\nQuestion: {question}"
)
print("\nANSWER:", answer.content)

# Experiment: ask something the docs don't cover, e.g. "Does RideEase operate in Dubai?"
# Notice the retriever STILL returns 3 chunks: it always returns *something*.
# Phase 2 fixes that with a grader.
