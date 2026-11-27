from src.kb.build_index import chunk_article


def test_chunk_article_skips_short_paragraphs_and_splits_long_paragraphs():
    text = "tiny\n\n" + " ".join(["substantive"] * 601)

    chunks = chunk_article(text, "art28", max_words=300)

    assert [chunk["source_id"] for chunk in chunks] == ["art28-p1", "art28-p2"]
    assert all(len(chunk["text"].split()) <= 300 for chunk in chunks)
    assert all(chunk["article"] == "art28" for chunk in chunks)


def test_chunk_article_skips_blank_and_short_chunks():
    chunks = chunk_article(" \n\nshort\n\nThis paragraph contains enough text to pass the minimum length.", "art32")

    assert len(chunks) == 1
    assert chunks[0]["source_id"] == "art32-p1"
