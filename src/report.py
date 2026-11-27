import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


def build_report(
    contract_name: str,
    findings: List[Dict[str, object]],
    missing_requirements: List[Dict[str, object]],
    models: Dict[str, str],
) -> Dict[str, object]:
    return {
        "contract": contract_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "models": models,
        "findings": findings,
        "missing_requirements": missing_requirements,
    }


def _markdown(report: Dict[str, object]) -> str:
    lines = [
        f"# GDPR compliance report: {report['contract']}",
        "",
        f"- **Timestamp (UTC):** {report['timestamp']}",
        f"- **Embedding model:** {report['models'].get('embedding', 'not used')}",
        f"- **LLM model:** {report['models'].get('llm', 'not used')}",
        "",
        "## Missing or partial checklist requirements",
        "",
        "| Requirement | Status | Why flagged | GDPR rule to check | Evidence |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in report["missing_requirements"]:
        if item.get("status") != "present":
            title = str(item.get("short_title", item.get("requirement_id", ""))).replace("|", "\\|")
            reason = str(item.get("reason", "")).replace("|", "\\|").replace("\n", " ")
            article = str(item.get("related_article", ""))
            if article.startswith("art"):
                article_number = article[3:]
                article = (
                    f"Articles {article_number}"
                    if "-" in article_number
                    else f"Article {article_number}"
                )
            rule = str(item.get("gdpr_requirement", "")).replace("|", "\\|").replace("\n", " ")
            if article:
                rule = f"**{article}:** {rule}"
            evidence = str(item.get("evidence") or "—").replace("|", "\\|").replace("\n", " ")
            lines.append(
                f"| {title} | {item.get('status', 'unknown')} | {reason} | {rule} | {evidence} |"
            )
    if not any(item.get("status") != "present" for item in report["missing_requirements"]):
        lines.append("| None | All listed requirements are marked present | — | — | — |")

    lines.extend(["", "## Clause findings", ""])
    if not report["findings"]:
        lines.append("No GDPR-relevant clauses were selected by the rule-based filter.")
    for index, finding in enumerate(report["findings"], start=1):
        lines.extend(
            [
                f"### Finding {index}: {finding.get('clause_id', 'Clause')}",
                "",
                f"- **Verdict:** {finding.get('verdict', 'unknown')}",
                f"- **Why this clause was flagged:** {finding.get('reason', '')}",
                f"- **GDPR requirement:** {finding.get('gdpr_requirement', '')}",
                f"- **Cited GDPR source:** {finding.get('article_cited') or 'None'}",
            ]
        )
        related_articles = finding.get("related_articles", [])
        if related_articles:
            lines.append(
                f"- **Related GDPR articles:** {', '.join(related_articles)}"
            )
        if finding.get("suggested_fix"):
            lines.append(f"- **Suggested fix:** {finding['suggested_fix']}")
        lines.extend(
            [
                "- **Contract clause text:**",
                f"  > {str(finding.get('clause_text', '')).replace(chr(10), chr(10) + '  > ')}",
                "- **Retrieved GDPR text:**",
            ]
        )
        sources = finding.get("retrieved_sources", [])
        if sources:
            for source in sources:
                text = str(source.get("text", "")).replace("\n", " ")
                lines.append(
                    f"  - `{source.get('source')}` (score {source.get('score', 0):.4f}): {text}"
                )
        elif finding.get("related_articles"):
            lines.append("  - Not retrieved in rules-only mode; see the checklist summaries above.")
        else:
            lines.append("  - Not retrieved (rules-only mode).")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_report(
    report: Dict[str, object], output_dir: Path, stem: str
) -> tuple[Path, Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{stem}_report.json"
    markdown_path = output_dir / f"{stem}_report.md"
    json_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    markdown_path.write_text(_markdown(report), encoding="utf-8")
    return json_path, markdown_path
