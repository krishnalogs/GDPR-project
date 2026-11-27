import re
from typing import Dict, List

_NUMBERED_CLAUSE = re.compile(
    r"(?m)^\s*((?:\d+(?:\.\d+)*|[A-Z])(?:[.)])?)\s+([^\n]+)"
)


def split_into_clauses(text: str) -> List[Dict[str, str]]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        return []

    matches = list(_NUMBERED_CLAUSE.finditer(normalized))
    if len(matches) > 1:
        clauses = []
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(normalized)
            clause_text = normalized[match.start() : end].strip()
            clauses.append(
                {
                    "clause_id": match.group(1).rstrip(".)"),
                    "heading": match.group(2).strip(),
                    "text": clause_text,
                }
            )
        return clauses

    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", normalized) if part.strip()]
    if not paragraphs:
        paragraphs = [normalized]
    return [
        {
            "clause_id": str(index),
            "heading": paragraph.splitlines()[0][:120],
            "text": paragraph,
        }
        for index, paragraph in enumerate(paragraphs, start=1)
    ]
