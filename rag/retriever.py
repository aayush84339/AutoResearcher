"""
RAG Retriever
─────────────
Builds a FAISS VectorStore from the retrieved paper texts and exposes
a helper to fetch the most relevant chunks for any query string.
"""

from __future__ import annotations

from typing import List

from rag.vectorstore import VectorStore

_CHUNK_SIZE = 500   # characters per chunk
_MIN_CHUNK  = 100   # discard chunks shorter than this


def build_vectorstore(paper_texts: List[dict]) -> VectorStore:
    """
    Chunk all paper texts and index them in a VectorStore.

    Each chunk carries metadata: {"title": ..., "url": ...}
    """
    store = VectorStore()
    texts: list[str] = []
    metas: list[dict] = []

    for pt in paper_texts:
        raw = pt.get("text", "")
        title = pt.get("title", "")
        url   = pt.get("url", "")

        for start in range(0, len(raw), _CHUNK_SIZE):
            chunk = raw[start : start + _CHUNK_SIZE]
            if len(chunk) >= _MIN_CHUNK:
                texts.append(chunk)
                metas.append({"title": title, "url": url})

    if texts:
        store.add_documents(texts, metas)

    return store


def retrieve_context(store: VectorStore, query: str, top_k: int = 5) -> str:
    """
    Return a formatted string of the top-k relevant chunks for `query`.
    Returns an empty string if the store is empty.
    """
    results = store.search(query, top_k=top_k)
    if not results:
        return ""

    parts = [
        f"[Source: {r['metadata'].get('title', 'Unknown')}]\n{r['text']}"
        for r in results
    ]
    return "\n\n---\n\n".join(parts)
