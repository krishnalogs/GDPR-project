import argparse
import json
from pathlib import Path
from typing import Dict, List

from src.analysis.missing_clauses import analyze_missing_clauses
from src.analysis.rule_checks import requirement_status
from src.clause_splitter import split_into_clauses
from src.config import CHECKLIST_PATH, LLM_MODEL, ROOT_DIR, TOP_K
from src.kb.retriever import search
from src.parser import extract_pdf_text
import ollama

LABELS_PATH = ROOT_DIR / "data" / "eval" / "labels.json"


def _llm_without_retrieval(
    clauses: List[Dict[str, str]], checklist: List[Dict[str, str]]
) -> List[Dict[str, object]]:
    contract_text = "\n\n".join(clause["text"] for clause in clauses)
    results = []
    for requirement in checklist:
        prompt = (
            "Assess whether the contract text satisfies this checklist requirement. "
            "Use only the contract text. Return JSON with status: present, partial, "
            "or missing. Do not invent evidence.\n\n"
            f"Requirement: {json.dumps(requirement, ensure_ascii=False)}\n"
            f"Contract:\n{contract_text}"
        )
        response = ollama.chat(
            model=LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            format="json",
            options={"temperature": 0},
        )
        status = json.loads(response["message"]["content"]).get("status")
        if status not in {"present", "partial", "missing"}:
            raise ValueError(f"Invalid evaluation result for {requirement['id']}: {status}")
        results.append({"requirement_id": requirement["id"], "status": status})
    return results


def _metrics(expected: List[str], predicted: List[str]) -> Dict[str, float]:
    if not expected:
        return {"accuracy": 0.0, "precision": 0.0, "recall": 0.0}
    expected_positive = [value != "missing" for value in expected]
    predicted_positive = [value != "missing" for value in predicted]
    true_positive = sum(a and b for a, b in zip(expected_positive, predicted_positive))
    false_positive = sum(not a and b for a, b in zip(expected_positive, predicted_positive))
    false_negative = sum(a and not b for a, b in zip(expected_positive, predicted_positive))
    return {
        "accuracy": sum(a == b for a, b in zip(expected, predicted)) / len(expected),
        "precision": true_positive / (true_positive + false_positive)
        if true_positive + false_positive
        else 0.0,
        "recall": true_positive / (true_positive + false_negative)
        if true_positive + false_negative
        else 0.0,
    }


def evaluate(labels_path: Path = LABELS_PATH) -> Dict[str, object]:
    labels = json.loads(Path(labels_path).read_text(encoding="utf-8"))
    checklist = json.loads(CHECKLIST_PATH.read_text(encoding="utf-8"))
    requirement_by_id = {item["id"]: item for item in checklist}
    mode_expected = {"rules_only": [], "llm_without_retrieval": [], "rag": []}
    mode_predicted = {"rules_only": [], "llm_without_retrieval": [], "rag": []}
    retrieval_hits = 0
    retrieval_expected = 0

    for sample in labels.get("samples", []):
        contract_path = Path(sample["contract_file"])
        if not contract_path.is_absolute():
            contract_path = ROOT_DIR / contract_path
        clauses = split_into_clauses(extract_pdf_text(contract_path))
        expected_results = sample["expected_results"]
        expected_articles = sample.get("expected_articles", {})
        rules = [
            requirement_status(requirement_by_id[item_id], clauses)
            for item_id in expected_results
        ]
        llm = _llm_without_retrieval(
            clauses, [requirement_by_id[item_id] for item_id in expected_results]
        )
        rag = analyze_missing_clauses(
            clauses, [requirement_by_id[item_id] for item_id in expected_results]
        )
        predicted_by_mode = {
            "rules_only": {item["requirement_id"]: item["status"] for item in rules},
            "llm_without_retrieval": {item["requirement_id"]: item["status"] for item in llm},
            "rag": {item["requirement_id"]: item["status"] for item in rag},
        }

        for item_id, expected_status in expected_results.items():
            for mode in mode_expected:
                mode_expected[mode].append(expected_status)
                mode_predicted[mode].append(predicted_by_mode[mode][item_id])
            expected_article = expected_articles.get(item_id)
            if expected_article:
                retrieval_expected += 1
                retrieved = search(requirement_by_id[item_id]["description"], k=TOP_K)
                if any(
                    item["source"] == expected_article
                    or item["source"].startswith(f"{expected_article}-")
                    for item in retrieved
                ):
                    retrieval_hits += 1

    results = {mode: _metrics(mode_expected[mode], mode_predicted[mode]) for mode in mode_expected}
    results["retrieval_hit_rate"] = (
        retrieval_hits / retrieval_expected if retrieval_expected else 0.0
    )
    return results


def main():
    parser = argparse.ArgumentParser(description="Evaluate labelled GDPR contract samples")
    parser.add_argument("--labels", type=Path, default=LABELS_PATH)
    args = parser.parse_args()
    results = evaluate(args.labels)
    for mode in ("rules_only", "llm_without_retrieval", "rag"):
        metrics = results[mode]
        print(
            f"{mode}: accuracy={metrics['accuracy']:.3f}, "
            f"precision={metrics['precision']:.3f}, recall={metrics['recall']:.3f}"
        )
    print(f"retrieval_hit_rate: {results['retrieval_hit_rate']:.3f}")


if __name__ == "__main__":
    main()
