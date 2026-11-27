from src.clause_splitter import split_into_clauses


def test_split_into_numbered_clauses_preserves_ids_and_text():
    clauses = split_into_clauses(
        "1. Processing\nThe processor handles personal data.\n\n"
        "2. Security\nThe processor protects information."
    )

    assert [clause["clause_id"] for clause in clauses] == ["1", "2"]
    assert clauses[0]["heading"] == "Processing"
    assert "handles personal data" in clauses[0]["text"]
    assert clauses[1]["heading"] == "Security"


def test_split_into_clauses_falls_back_to_paragraphs_and_handles_empty_text():
    clauses = split_into_clauses("First paragraph.\n\nSecond paragraph.")

    assert [clause["clause_id"] for clause in clauses] == ["1", "2"]
    assert split_into_clauses(" \r\n ") == []
