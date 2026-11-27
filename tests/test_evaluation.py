import json
import sys

from src.evaluation import evaluate as evaluation


def test_llm_without_retrieval_returns_valid_checklist_status(monkeypatch):
    monkeypatch.setattr(
        evaluation.ollama,
        "chat",
        lambda **kwargs: {"message": {"content": json.dumps({"status": "partial"})}},
    )

    results = evaluation._llm_without_retrieval(
        [{"text": "The processor provides assistance."}],
        [{"id": "assistance", "short_title": "Assistance", "description": "Help"}],
    )

    assert results == [{"requirement_id": "assistance", "status": "partial"}]


def test_metrics_calculates_exact_accuracy_and_binary_precision_recall():
    metrics = evaluation._metrics(
        ["present", "missing", "partial"],
        ["present", "present", "missing"],
    )

    assert metrics == {"accuracy": 1 / 3, "precision": 0.5, "recall": 0.5}
    assert evaluation._metrics([], []) == {
        "accuracy": 0.0,
        "precision": 0.0,
        "recall": 0.0,
    }


def test_evaluate_runs_all_modes_and_retrieval_hit_rate(monkeypatch, tmp_path):
    checklist_path = tmp_path / "checklist.json"
    checklist_path.write_text(
        json.dumps(
            [
                {
                    "id": "instructions",
                    "short_title": "Instructions",
                    "description": "Documented instructions",
                }
            ]
        ),
        encoding="utf-8",
    )
    labels_path = tmp_path / "labels.json"
    labels_path.write_text(
        json.dumps(
            {
                "samples": [
                    {
                        "contract_file": "sample.pdf",
                        "expected_results": {"instructions": "present"},
                        "expected_articles": {"instructions": "art28"},
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(evaluation, "CHECKLIST_PATH", checklist_path)
    monkeypatch.setattr(evaluation, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(evaluation, "extract_pdf_text", lambda path: "text")
    monkeypatch.setattr(
        evaluation,
        "split_into_clauses",
        lambda text: [{"clause_id": "1", "heading": "Processing", "text": "instructions"}],
    )
    monkeypatch.setattr(
        evaluation,
        "requirement_status",
        lambda requirement, clauses: {
            "requirement_id": requirement["id"],
            "status": "present",
        },
    )
    monkeypatch.setattr(
        evaluation,
        "_llm_without_retrieval",
        lambda clauses, checklist: [
            {"requirement_id": "instructions", "status": "present"}
        ],
    )
    monkeypatch.setattr(
        evaluation,
        "analyze_missing_clauses",
        lambda clauses, checklist: [
            {"requirement_id": "instructions", "status": "present"}
        ],
    )
    monkeypatch.setattr(
        evaluation,
        "search",
        lambda query, k: [{"source": "art28-p1", "score": 0.9}],
    )

    result = evaluation.evaluate(labels_path)

    assert result["rules_only"]["accuracy"] == 1.0
    assert result["llm_without_retrieval"]["accuracy"] == 1.0
    assert result["rag"]["accuracy"] == 1.0
    assert result["retrieval_hit_rate"] == 1.0


def test_main_prints_evaluation_metrics(monkeypatch, capsys):
    monkeypatch.setattr(
        evaluation,
        "evaluate",
        lambda path: {
            "rules_only": {"accuracy": 1.0, "precision": 0.9, "recall": 0.8},
            "llm_without_retrieval": {"accuracy": 0.7, "precision": 0.6, "recall": 0.5},
            "rag": {"accuracy": 0.8, "precision": 0.7, "recall": 0.6},
            "retrieval_hit_rate": 0.75,
        },
    )
    monkeypatch.setattr(sys, "argv", ["evaluate"])

    evaluation.main()

    output = capsys.readouterr().out
    assert "rules_only: accuracy=1.000" in output
    assert "retrieval_hit_rate: 0.750" in output
