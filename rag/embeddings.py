"""
Embeddings helper.
Loads the all-MiniLM-L6-v2 sentence-transformer model (downloaded once,
then cached by HuggingFace) and exposes simple encode functions.
"""

from __future__ import annotations

from typing import List

import numpy as np

_model = None  # lazy singleton


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model


def embed_texts(texts: List[str]) -> np.ndarray:
    """Embed a list of strings → (N, 384) float32 array."""
    model = _get_model()
    return model.encode(texts, show_progress_bar=False, convert_to_numpy=True)


def embed_query(query: str) -> np.ndarray:
    """Embed a single query string → (384,) float32 vector."""
    return embed_texts([query])[0]
