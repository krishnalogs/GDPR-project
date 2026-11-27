import json

import numpy as np
import pytest

from src.kb import build_index as indexer


def test_batches_yield_all_items_in_order():
    items = [{"text": str(index)} for index in range(5)]

    assert list(indexer._batches(items, 2)) == [items[:2], items[2:4], items[4:]]


def test_build_index_embeds_batches_and_saves_chunks(monkeypatch, tmp_path):
    source_dir = tmp_path / "gdpr"
    source_dir.mkdir()
    (source_dir / "art28.txt").write_text(
        "First paragraph with enough legal text to form an index chunk.\n\n"
        "Second paragraph with enough legal text to form another index chunk.",
        encoding="utf-8",
    )
    vectors_path = tmp_path / "index" / "vectors.npy"
    chunks_path = tmp_path / "index" / "chunks.json"
    monkeypatch.setattr(indexer, "GDPR_DIR", source_dir)
    monkeypatch.setattr(indexer, "INDEX_VECTORS_PATH", vectors_path)
    monkeypatch.setattr(indexer, "INDEX_CHUNKS_PATH", chunks_path)
    calls = []

    def fake_embed(model, input):
        calls.append(input)
        return {"embeddings": [[float(len(calls)), 1.0] for _ in input]}

    monkeypatch.setattr(indexer.ollama, "embed", fake_embed)

    assert indexer.build_index(batch_size=1) == 2
    chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
    vectors = np.load(vectors_path)
    assert len(calls) == 2
    assert [chunk["source_id"] for chunk in chunks] == ["art28-p1", "art28-p2"]
    assert vectors.shape == (2, 2)


def test_build_index_errors_when_source_folder_is_empty(monkeypatch, tmp_path):
    source_dir = tmp_path / "gdpr"
    source_dir.mkdir()
    monkeypatch.setattr(indexer, "GDPR_DIR", source_dir)

    with pytest.raises(FileNotFoundError, match="No GDPR .txt source files"):
        indexer.build_index()
