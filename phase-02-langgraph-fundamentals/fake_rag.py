"""
Plain-Python stand-ins for a retriever, a grader and a rewriter, so scripts 03–05 run
WITHOUT an API key. They behave the way the real ones do in the ways that matter:

  - fake_retrieve is DETERMINISTIC: same question → same docs, every time.
  - fake_grade only passes a doc if it shares at least 2 meaningful words with the question.
  - fake_rewrite always produces DIFFERENT wording, and sometimes better wording.

Not part of the lesson itself. Script 06 swaps these for a real LLM and embeddings.
"""

import re

KNOWLEDGE_BASE = {
    "fares": "Base fare is 150 PKR plus 55 PKR per km for Mini rides in Karachi.",
    "cancellation": "Riders can cancel free within 2 minutes; after that a cancellation fee of 100 PKR applies.",
    "refunds": "Refunds to cards take 5-7 working days; wallet refunds are instant.",
    "safety": "Share your ride live with 3 trusted contacts or press SOS for the safety team.",
}

STOPWORDS = {"the", "a", "an", "is", "if", "i", "my", "do", "does", "what", "how", "to",
             "for", "of", "in", "on", "get", "can", "it", "me", "after", "and", "or", "you"}

# A tiny "thesaurus" so the fake rewriter can sometimes improve a question
BETTER_WORDING = {
    "bail": "cancel", "bails": "cancel", "ditch": "cancel",
    "money back": "refund", "charge": "fee", "charged": "fee",
}


def words(text: str) -> set[str]:
    """Meaningful words, with a crude plural strip so 'cards' matches 'card'."""
    found = re.findall(r"[a-z]+", text.lower())
    return {w.rstrip("s") if len(w) > 3 else w for w in found if w not in STOPWORDS}


def fake_retrieve(question: str, k: int = 2) -> list[str]:
    """Rank docs by word overlap with the question. Always returns k docs, even bad ones."""
    q = words(question)
    ranked = sorted(KNOWLEDGE_BASE.values(), key=lambda d: (-len(q & words(d)), d))
    return ranked[:k]


def fake_grade(doc: str, question: str) -> bool:
    """A doc is 'relevant' if it shares at least 2 meaningful words with the question."""
    return len(words(question) & words(doc)) >= 2


def fake_rewrite(question: str, attempt: int) -> str:
    """Replace slang with clearer words; otherwise just rephrase (new wording every time)."""
    new = question.lower()
    for slang, clear in BETTER_WORDING.items():
        new = re.sub(rf"\b{slang}\b", clear, new)
    if new == question.lower():
        new = f"{question} (rephrased v{attempt})"   # different text, same meaning
    return new
