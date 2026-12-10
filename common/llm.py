"""
One place that decides which model and embeddings every script uses.

Change CHAT_MODEL / EMBEDDING_MODEL in your .env file to switch provider.
The format is "provider:model-name", e.g. "openai:gpt-4.1-mini".
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")

DEFAULT_CHAT_MODEL = "google_genai:gemini-2.5-flash"
DEFAULT_EMBEDDING_MODEL = "google_genai:models/gemini-embedding-001"


def get_model(**kwargs):
    """Return a chat model. kwargs (e.g. temperature=0) are passed through."""
    return init_chat_model(os.getenv("CHAT_MODEL", DEFAULT_CHAT_MODEL), **kwargs)


def get_embeddings():
    """Return an embeddings model (turns text into vectors for RAG)."""
    return init_embeddings(os.getenv("EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL))


def load_ride_ease_docs():
    """Load the small fictional help-centre docs in data/ride_ease_docs/ as LangChain Documents."""
    from langchain_core.documents import Document

    folder = REPO_ROOT / "data" / "ride_ease_docs"
    return [
        Document(page_content=p.read_text(encoding="utf-8"), metadata={"source": p.name})
        for p in sorted(folder.glob("*.md"))
    ]
