import json

import pytest

from src.analysis import missing_clauses


def test_analyze_missing_clauses_embeds_contract_once_and_returns_exact_evidence(monkeypatch):
    clauses = [
        {"clause_id": "1", "text": "The processor shall keep personnel data confidential."},
        {"clause_id": "2", "text": "The controller may inspect security records."},
    ]
    checklist = [
        {
            "id": "confidentiality",
            "short_title": "Personnel confidentiality",
            "description": "Ensure personnel are bound by confidentiality duties.",
        }
    ]
    embed_calls = []
    responses = [
        json.dumps(
            {
                "status": "present",
                "matching_clause_index": 0,
                "reason": "The clause expressly requires personnel confidentiality.",
            }
        )
    ]

    def fake_embed(model, input):
        embed_calls.append(input)
        if len(input) == 2:
            return {"embeddings": [[1.0, 0.0], [0.0, 1.0]]}
        return {"embeddings": [[1.0, 0.0]]}

    monkeypatch.setattr(missing_clauses.ollama, "embed", fake_embed)
    monkeypatch.setattr(
        missing_clauses.ollama,
        "chat",
        lambda **kwargs: {"message": {"content": responses.pop(0)}},
    )

    results = missing_clauses.analyze_missing_clauses(clauses, checklist)

    assert len(embed_calls) == 2
    assert embed_calls[0] == [clause["text"] for clause in clauses]
    assert results[0]["status"] == "present"
    assert "personnel confidentiality" in results[0]["reason"]
    assert results[0]["evidence"] == clauses[0]["text"]
    assert results[0]["gdpr_requirement"] == checklist[0]["description"]


def test_analyze_missing_clauses_handles_no_contract_clauses_without_model(monkeypatch):
    checklist = [{"id": "audit", "short_title": "Audit", "description": "Audit rights"}]
    monkeypatch.setattr(
        missing_clauses.ollama,
        "chat",
        lambda **kwargs: pytest.fail("No model call expected"),
    )

    results = missing_clauses.analyze_missing_clauses([], checklist)

    assert results[0]["status"] == "missing"
    assert results[0]["evidence"] is None
    assert results[0]["reason"]


def test_analyze_missing_clauses_retries_response_without_specific_reason(monkeypatch):
    clauses = [{"clause_id": "1", "text": "Personal data clause"}]
    checklist = [{"id": "test", "short_title": "Test", "description": "Test rule"}]
    responses = [
        json.dumps({"status": "missing", "matching_clause_index": None}),
        json.dumps(
            {
                "status": "missing",
                "matching_clause_index": None,
                "reason": "No candidate clause describes this obligation.",
            }
        ),
    ]
    monkeypatch.setattr(
        missing_clauses.ollama,
        "embed",
        lambda model, input: {"embeddings": [[1.0, 0.0]]},
    )
    monkeypatch.setattr(
        missing_clauses.ollama,
        "chat",
        lambda **kwargs: {"message": {"content": responses.pop(0)}},
    )

    result = missing_clauses.analyze_missing_clauses(clauses, checklist)

    assert result[0]["status"] == "missing"
    assert result[0]["reason"] == "No candidate clause describes this obligation."


def test_analyze_missing_clauses_rejects_nonpositive_candidate_count():
    with pytest.raises(ValueError, match="greater than zero"):
        missing_clauses.analyze_missing_clauses([], [], candidates_per_requirement=0)
