from src.analysis.rule_checks import filter_gdpr_clauses, requirement_status


def test_filter_gdpr_clauses_keeps_relevant_clauses_only():
    clauses = [
        {"clause_id": "1", "text": "The processor safeguards personal data."},
        {"clause_id": "2", "text": "The parties agree on the service price."},
    ]

    assert [item["clause_id"] for item in filter_gdpr_clauses(clauses)] == ["1"]


def test_requirement_status_returns_matching_evidence_or_missing():
    requirement = {
        "id": "confidentiality",
        "short_title": "Personnel confidentiality",
        "description": "Ensure personnel are bound by confidentiality obligations.",
    }
    matching = {"clause_id": "3", "text": "Personnel must comply with confidentiality duties."}

    present = requirement_status(requirement, [matching])
    missing = requirement_status(requirement, [])

    assert present["status"] == "present"
    assert present["evidence"] == matching["text"]
    assert missing["status"] == "missing"
    assert missing["evidence"] is None
