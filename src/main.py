import argparse
import json
import re
from pathlib import Path
from typing import Dict, List

from src.analysis.missing_clauses import analyze_missing_clauses
from src.analysis.rag_check import check_clause
from src.analysis.rule_checks import (
    articles_for_terms,
    filter_gdpr_clauses,
    matched_gdpr_terms,
    requirement_status,
)
from src.config import CHECKLIST_PATH, EMBED_MODEL, LLM_MODEL, REPORTS_DIR
from src.clause_splitter import split_into_clauses
from src.parser import extract_pdf_text
from src.report import build_report, write_report


def _load_checklist() -> List[Dict[str, str]]:
    return json.loads(CHECKLIST_PATH.read_text(encoding="utf-8"))


def _article_labels(article_ids: List[str]) -> List[str]:
    labels = []
    for article_id in article_ids:
        number = article_id.removeprefix("art")
        labels.append(f"Articles {number}" if "-" in number else f"Article {number}")
    return labels


def run_pipeline(contract_path: Path, no_rag: bool = False, output_dir: Path = REPORTS_DIR):
    contract_path = Path(contract_path)
    clauses = split_into_clauses(extract_pdf_text(contract_path))
    selected_clauses = filter_gdpr_clauses(clauses)
    checklist = _load_checklist()

    findings = []
    for index, clause in enumerate(selected_clauses, start=1):
        print(
            f"Analyzing clause {index}/{len(selected_clauses)}"
            f"{' (rules only)' if no_rag else ''}..."
        )
        if no_rag:
            matched_terms = matched_gdpr_terms(clause["text"])
            related_articles = _article_labels(articles_for_terms(matched_terms))
            analysis = {
                "verdict": "not_assessed",
                "article_cited": None,
                "reason": (
                    "The rule filter selected this clause because it contains "
                    f"GDPR-related wording ({', '.join(matched_terms)}). This is a "
                    "relevance signal, not a finding of non-compliance."
                ),
                "gdpr_requirement": (
                    "Rules-only mode does not assess a clause against the legal text. "
                    "See the checklist below for the related requirement summaries."
                ),
                "related_articles": related_articles,
                "retrieved_sources": [],
            }
        else:
            analysis = check_clause(clause["text"])
        findings.append(
            {
                "clause_id": clause["clause_id"],
                "heading": clause["heading"],
                "clause_text": clause["text"],
                **analysis,
            }
        )

    if no_rag:
        missing_requirements = [
            requirement_status(requirement, clauses) for requirement in checklist
        ]
    else:
        missing_requirements = analyze_missing_clauses(clauses, checklist)

    report = build_report(
        contract_name=contract_path.name,
        findings=findings,
        missing_requirements=missing_requirements,
        models={
            "embedding": "not used" if no_rag else EMBED_MODEL,
            "llm": "not used" if no_rag else LLM_MODEL,
        },
    )
    safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", contract_path.stem)
    paths = write_report(report, output_dir, safe_stem)
    print(f"JSON report: {paths[0]}")
    print(f"Markdown report: {paths[1]}")
    return report


def main():
    parser = argparse.ArgumentParser(description="Local GDPR contract compliance checker")
    parser.add_argument("contract", type=Path, help="Path to a text-based contract PDF")
    parser.add_argument(
        "--no-rag",
        action="store_true",
        help="Run the rule-based filter and checklist heuristics without Ollama",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPORTS_DIR,
        help="Directory for JSON and Markdown reports",
    )
    args = parser.parse_args()
    run_pipeline(args.contract, no_rag=args.no_rag, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
