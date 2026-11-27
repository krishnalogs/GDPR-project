import sys

from src import main as pipeline


def _sample_clauses():
    return [
        {
            "clause_id": "1",
            "heading": "Processing",
            "text": "The processor processes personal data under instructions.",
        },
        {
            "clause_id": "2",
            "heading": "Payment",
            "text": "The parties agree on payment terms.",
        },
    ]


def test_load_checklist_reads_the_project_checklist():
    checklist = pipeline._load_checklist()

    assert checklist
    assert checklist[0]["id"]
    assert checklist[0]["short_title"]


def test_run_pipeline_checks_only_rule_filtered_clauses(monkeypatch, tmp_path):
    checked = []
    monkeypatch.setattr(pipeline, "extract_pdf_text", lambda path: "contract text")
    monkeypatch.setattr(pipeline, "split_into_clauses", lambda text: _sample_clauses())
    monkeypatch.setattr(
        pipeline,
        "_load_checklist",
        lambda: [
            {
                "id": "instructions",
                "short_title": "Instructions",
                "description": "Documented instructions",
                "related_article": "art28",
            }
        ],
    )
    monkeypatch.setattr(
        pipeline,
        "check_clause",
        lambda text: checked.append(text)
        or {
            "verdict": "partial",
            "article_cited": "art28-p1",
            "reason": "Partial coverage",
            "suggested_fix": "Clarify instructions",
            "retrieved_sources": [],
        },
    )
    monkeypatch.setattr(
        pipeline,
        "analyze_missing_clauses",
        lambda clauses, checklist: [
            {"requirement_id": "instructions", "short_title": "Instructions", "status": "missing"}
        ],
    )

    report = pipeline.run_pipeline(tmp_path / "contract.pdf", output_dir=tmp_path / "reports")

    assert checked == [_sample_clauses()[0]["text"]]
    assert len(report["findings"]) == 1
    assert (tmp_path / "reports" / "contract_report.json").exists()
    assert (tmp_path / "reports" / "contract_report.md").exists()


def test_run_pipeline_rules_only_does_not_call_ollama(monkeypatch, tmp_path):
    monkeypatch.setattr(pipeline, "extract_pdf_text", lambda path: "contract text")
    monkeypatch.setattr(pipeline, "split_into_clauses", lambda text: _sample_clauses())
    monkeypatch.setattr(
        pipeline,
        "_load_checklist",
        lambda: [
            {
                "id": "instructions",
                "short_title": "Instructions",
                "description": "Documented instructions",
                "related_article": "art28",
            }
        ],
    )
    monkeypatch.setattr(
        pipeline,
        "check_clause",
        lambda text: (_ for _ in ()).throw(AssertionError("RAG should be disabled")),
    )

    report = pipeline.run_pipeline(
        tmp_path / "contract.pdf",
        no_rag=True,
        output_dir=tmp_path / "reports",
    )

    assert report["models"] == {"embedding": "not used", "llm": "not used"}
    assert report["findings"][0]["verdict"] == "not_assessed"
    assert "not a finding of non-compliance" in report["findings"][0]["reason"]
    assert "suggested_fix" not in report["findings"][0]
    markdown = (tmp_path / "reports" / "contract_report.md").read_text(
        encoding="utf-8"
    )
    assert "**Verdict:** not_assessed" in markdown
    assert "Article 28" in markdown
    assert "Suggested fix" not in markdown


def test_main_parses_cli_arguments(monkeypatch, tmp_path):
    captured = []
    monkeypatch.setattr(
        pipeline,
        "run_pipeline",
        lambda contract, no_rag, output_dir: captured.append(
            (contract, no_rag, output_dir)
        ),
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["src.main", "contract.pdf", "--no-rag", "--output-dir", str(tmp_path)],
    )

    pipeline.main()

    assert captured == [(pipeline.Path("contract.pdf"), True, tmp_path)]
