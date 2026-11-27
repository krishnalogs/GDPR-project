import json

from src.report import build_report, write_report


def test_report_writes_json_and_markdown_with_missing_requirements(tmp_path):
    report = build_report(
        "contract.pdf",
        [
            {
                "clause_id": "2",
                "clause_text": "The processor shall protect data.",
                "verdict": "partial",
                "article_cited": "art32-p1",
                "retrieved_sources": [
                    {"source": "art32-p1", "score": 0.8, "text": "Use security measures."}
                ],
                "reason": "Security is only partly covered.",
                "gdpr_requirement": "Article 32 requires appropriate security measures.",
                "suggested_fix": "Add detail.",
            }
        ],
        [
            {
                "requirement_id": "art28-audit",
                "short_title": "Audit rights",
                "status": "missing",
                "reason": "No audit or inspection right was identified.",
                "related_article": "art28",
                "gdpr_requirement": "Allow compliance audits or inspections.",
                "evidence": None,
            }
        ],
        {"embedding": "nomic-embed-text", "llm": "llama3.2:3b"},
    )

    json_path, markdown_path = write_report(report, tmp_path, "contract")

    saved = json.loads(json_path.read_text(encoding="utf-8"))
    markdown = markdown_path.read_text(encoding="utf-8")
    assert saved["findings"][0]["clause_text"] == "The processor shall protect data."
    assert saved["models"]["llm"] == "llama3.2:3b"
    assert "Audit rights" in markdown
    assert "Why flagged" in markdown
    assert "No audit or inspection right was identified." in markdown
    assert "Article 28" in markdown
    assert "Article 32 requires appropriate security measures." in markdown
    assert "art32-p1" in markdown
