import json
from functools import lru_cache
from typing import Dict, List

import numpy as np

from src.config import (
    EMBED_MODEL,
    INDEX_CHUNKS_PATH,
    INDEX_VECTORS_PATH,
    TOP_K,
)
import ollama


@lru_cache(maxsize=1)
def _load_index():
    if not INDEX_VECTORS_PATH.exists() or not INDEX_CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "GDPR vector index is missing; run python -m src.kb.build_index first."
        )
    vectors = np.load(INDEX_VECTORS_PATH)
    chunks = json.loads(INDEX_CHUNKS_PATH.read_text(encoding="utf-8"))
    if len(vectors) != len(chunks):
        raise ValueError("GDPR vector index and chunk metadata have different lengths.")
    return vectors.astype(np.float32), chunks


def _normalize(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(norms == 0, 1, norms)


def search(query: str, k: int = TOP_K) -> List[Dict[str, object]]:
    if k <= 0:
        raise ValueError("k must be greater than zero.")
    vectors, chunks = _load_index()
    response = ollama.embed(model=EMBED_MODEL, input=[query])
    query_vector = np.asarray(response["embeddings"][0], dtype=np.float32).reshape(1, -1)
    if query_vector.shape[1] != vectors.shape[1]:
        raise ValueError("Query embedding dimension does not match the saved index.")

    scores = (_normalize(vectors) @ _normalize(query_vector).T).reshape(-1)
    top_indices = np.argsort(scores)[::-1][: min(k, len(chunks))]
    return [
        {
            "source": chunks[index]["source_id"],
            "text": chunks[index]["text"],
            "score": float(scores[index]),
        }
        for index in top_indices
    ]
