from src.analysis.rule_checks import (
    articles_for_terms,
    filter_gdpr_clauses,
    matched_gdpr_terms,
    requirement_status,
)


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


def test_requirement_status_does_not_match_generic_processing_wording():
    requirement = {
        "id": "art28-subject-duration",
        "short_title": "Subject matter and duration",
        "description": "Specify the subject matter and duration of the processing.",
        "related_article": "art28",
    }
    clauses = [{"clause_id": "1", "text": "The processor processes personal data."}]

    result = requirement_status(requirement, clauses)

    assert result["status"] == "missing"
    assert result["evidence"] is None
    assert result["related_article"] == "art28"
    assert "No contract wording" in result["reason"]


def test_requirement_status_ignores_generic_notice_without_subprocessor_context():
    requirement = {
        "id": "art28-subprocessors",
        "short_title": "Sub-processor conditions",
        "description": "Set conditions for engaging sub-processors.",
        "related_article": "art28",
    }
    clauses = [{"clause_id": "1", "text": "Either party may end services with written notice."}]

    result = requirement_status(requirement, clauses)

    assert result["status"] == "missing"
    assert result["evidence"] is None


def test_matched_terms_map_to_specific_related_articles():
    terms = matched_gdpr_terms(
        "The processor must notify the controller of breaches and maintain security."
    )

    assert "processor" in terms
    assert "breach" in terms
    assert articles_for_terms(terms) == ["art28", "art32", "art33"]
