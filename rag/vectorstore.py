"""
In-memory FAISS vector store.
Builds a flat L2 index over paper text chunks for similarity search.
"""

from __future__ import annotations

from typing import List

import numpy as np

from rag.embeddings import embed_texts, embed_query

_EMBEDDING_DIM = 384  # all-MiniLM-L6-v2 output dimension


class VectorStore:
    """Simple FAISS wrapper that stores chunks alongside their embeddings."""

    def __init__(self) -> None:
        self._index = None   # built lazily
        self._chunks: list[dict] = []  # {"text": ..., "metadata": {...}}

    # ── Population ─────────────────────────────────────────────────────────────

    def add_documents(
        self,
        texts: List[str],
        metadatas: List[dict] | None = None,
    ) -> None:
        """Add `texts` (with optional `metadatas`) to the index."""
        if not texts:
            return

        import faiss  # imported here so faiss-cpu is optional

        embeddings = embed_texts(texts).astype(np.float32)

        if self._index is None:
            self._index = faiss.IndexFlatL2(_EMBEDDING_DIM)

        self._index.add(embeddings)

        for i, text in enumerate(texts):
            meta = (metadatas or [{}])[i] if metadatas else {}
            self._chunks.append({"text": text, "metadata": meta})

    # ── Retrieval ──────────────────────────────────────────────────────────────

    def search(self, query: str, top_k: int = 5) -> List[dict]:
        """Return the `top_k` most similar chunks for `query`."""
        if self._index is None or self._index.ntotal == 0:
            return []

        q_vec = embed_query(query).astype(np.float32).reshape(1, -1)
        k = min(top_k, self._index.ntotal)
        _, indices = self._index.search(q_vec, k)

        return [self._chunks[idx] for idx in indices[0] if idx >= 0]

    @property
    def size(self) -> int:
        return self._index.ntotal if self._index else 0
