import re
from typing import Dict, Iterable, List

GDPR_TERMS = (
    "gdpr",
    "personal data",
    "data subject",
    "controller",
    "processor",
    "processing",
    "subprocessor",
    "sub-processor",
    "breach",
    "security",
    "audit",
    "transfer",
    "deletion",
    "confidential",
)

_STOP_WORDS = {
    "about", "after", "allow", "appropriate", "conditions", "data", "ensure",
    "including", "require", "requirements", "subject", "that", "the", "with",
}


def filter_gdpr_clauses(clauses: Iterable[Dict[str, str]]) -> List[Dict[str, str]]:
    return [
        clause
        for clause in clauses
        if any(term in clause["text"].lower() for term in GDPR_TERMS)
    ]


def requirement_status(
    requirement: Dict[str, str], clauses: Iterable[Dict[str, str]]
) -> Dict[str, object]:
    words = {
        word.lower()
        for word in re.findall(r"[a-zA-Z]{4,}", " ".join(
            (requirement.get("short_title", ""), requirement.get("description", ""))
        ))
        if word.lower() not in _STOP_WORDS
    }
    matches = [
        clause
        for clause in clauses
        if any(word in clause["text"].lower() for word in words)
    ]
    return {
        "requirement_id": requirement["id"],
        "short_title": requirement["short_title"],
        "status": "present" if matches else "missing",
        "evidence": matches[0]["text"] if matches else None,
    }
