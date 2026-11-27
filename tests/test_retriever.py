import json

import numpy as np

from src.kb import retriever


def test_search_returns_cosine_ranked_chunks(monkeypatch, tmp_path):
    vectors_path = tmp_path / "vectors.npy"
    chunks_path = tmp_path / "chunks.json"
    np.save(vectors_path, np.asarray([[0.0, 1.0], [1.0, 0.0]], dtype=np.float32))
    chunks_path.write_text(
        json.dumps(
            [
                {"source_id": "art32-p1", "text": "security measures"},
                {"source_id": "art28-p1", "text": "processor obligations"},
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(retriever, "INDEX_VECTORS_PATH", vectors_path)
    monkeypatch.setattr(retriever, "INDEX_CHUNKS_PATH", chunks_path)
    monkeypatch.setattr(
        retriever.ollama,
        "embed",
        lambda model, input: {"embeddings": [[1.0, 0.0]]},
    )
    retriever._load_index.cache_clear()
    try:
        results = retriever.search("processor", k=1)
    finally:
        retriever._load_index.cache_clear()

    assert len(results) == 1
    assert results[0]["source"] == "art28-p1"
    assert results[0]["score"] == 1.0
