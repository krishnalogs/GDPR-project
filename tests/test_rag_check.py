import json

from src.analysis import rag_check


def test_check_clause_retries_invalid_json_and_rejects_unverified_citation(monkeypatch):
    calls = []
    responses = ["not json", json.dumps({
        "verdict": "partial",
        "article_cited": "art99-p9",
        "reason": "Some requirements are addressed.",
        "gdpr_requirement": "Article 28 requires documented instructions.",
        "suggested_fix": "Clarify the scope.",
    })]
    retrieved = [{"source": "art28-p1", "text": "Extract text", "score": 0.9}]
    monkeypatch.setattr(rag_check, "search", lambda clause, k: retrieved)

    def fake_chat(**kwargs):
        calls.append(kwargs)
        return {"message": {"content": responses.pop(0)}}

    monkeypatch.setattr(rag_check.ollama, "chat", fake_chat)

    result = rag_check.check_clause("A processor clause")

    assert len(calls) == 2
    assert result["verdict"] == "partial"
    assert result["article_cited"] == "unverified_citation"
    assert result["retrieved_sources"] == retrieved
    assert result["gdpr_requirement"] == "Article 28 requires documented instructions."


def test_check_clause_returns_error_after_second_invalid_response(monkeypatch):
    monkeypatch.setattr(rag_check, "search", lambda clause, k: [])
    monkeypatch.setattr(
        rag_check.ollama,
        "chat",
        lambda **kwargs: {"message": {"content": "still not json"}},
    )

    result = rag_check.check_clause("A processor clause")

    assert result["verdict"] == "error"
    assert result["raw_text"] == "still not json"


def test_validate_analysis_response_marks_missing_citation_unverified():
    result = rag_check.validate_analysis_response(
        json.dumps(
            {
                "verdict": "partial",
                "article_cited": None,
                "reason": "The clause omits a specific obligation.",
                "gdpr_requirement": "Article 28 requires a processor contract.",
                "suggested_fix": "Add the missing obligation.",
            }
        ),
        [{"source": "art28-p3", "text": "Source extract", "score": 0.9}],
    )

    assert result["article_cited"] == "unverified_citation"
