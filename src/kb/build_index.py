import json
import re
from pathlib import Path
from typing import Dict, Iterable, List

import numpy as np

from src.config import EMBED_MODEL, GDPR_DIR, INDEX_CHUNKS_PATH, INDEX_VECTORS_PATH
import ollama


def chunk_article(
    text: str, article: str, max_words: int = 300, min_characters: int = 40
) -> List[Dict[str, str]]:
    """Split article text into paragraph chunks with stable article-local IDs."""
    chunks = []
    for paragraph in re.split(r"\n\s*\n", text.strip()):
        words = paragraph.split()
        if not words:
            continue
        parts = [
            " ".join(words[start : start + max_words])
            for start in range(0, len(words), max_words)
        ]
        for part in parts:
            if len(part) < min_characters:
                continue
            chunks.append(
                {
                    "source_id": f"{article}-p{len(chunks) + 1}",
                    "article": article,
                    "text": part,
                }
            )
    return chunks


def _batches(items: List[Dict[str, str]], batch_size: int) -> Iterable[List[Dict[str, str]]]:
    for start in range(0, len(items), batch_size):
        yield items[start : start + batch_size]


def build_index(batch_size: int = 64) -> int:
    if not GDPR_DIR.exists() or not any(GDPR_DIR.glob("*.txt")):
        raise FileNotFoundError(
            f"No GDPR .txt source files found in {GDPR_DIR}. "
            "Add authentic article text before building the index."
        )

    chunks = []
    for path in sorted(GDPR_DIR.glob("*.txt")):
        chunks.extend(
            chunk_article(
                path.read_text(encoding="utf-8"),
                article=path.stem,
            )
        )

    if not chunks:
        raise ValueError(f"No usable paragraph chunks found in {GDPR_DIR}.")

    vectors = []
    for batch in _batches(chunks, batch_size):
        response = ollama.embed(
            model=EMBED_MODEL,
            input=[chunk["text"] for chunk in batch],
        )
        vectors.extend(response["embeddings"])

    INDEX_VECTORS_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.save(INDEX_VECTORS_PATH, np.asarray(vectors, dtype=np.float32))
    INDEX_CHUNKS_PATH.write_text(
        json.dumps(chunks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Indexed {len(chunks)} GDPR paragraph chunks.")
    return len(chunks)


if __name__ == "__main__":
    build_index()
