"""Shared Python Docs question workflow for a caller-owned retrieval session."""
from . import answer
from .retrieval import CONTEXT_LIMIT, RetrievalSession


def ask(session: RetrievalSession, question: str, language=None, *, strict_evidence=False,
        trace=False, on_retrieved=None, ollama_transport=None):
    """Answer one question. Optionally observe the context and rankings before generation."""
    ranked, rankings = session.rank(question, trace=trace)
    hits = ranked[:CONTEXT_LIMIT]
    if on_retrieved is not None:
        on_retrieved(hits, rankings)
    token = answer._ollama_transport.set(ollama_transport)
    try:
        return answer.respond(question, hits, language, strict_evidence=strict_evidence)
    finally:
        answer._ollama_transport.reset(token)
