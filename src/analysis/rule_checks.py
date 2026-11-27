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

_REQUIREMENT_SIGNALS = {
    "art28-subject-duration": (
        ("subject matter", "scope of processing", "nature and purpose"),
        ("duration of processing", "processing duration", "term of the services", "for the term"),
    ),
    "art28-documented-instructions": (
        ("documented instructions", "written instructions"),
    ),
    "art28-confidentiality": (
        ("confidentiality", "confidential"),
        ("personnel", "staff", "persons authorised", "persons authorized", "employees"),
    ),
    "art28-security": (
        ("security measures", "technical and organisational measures", "technical and organizational measures"),
    ),
    "art28-subprocessors": (
        ("subprocessor", "sub-processor"),
        ("authorisation", "authorization", "prior written", "notice", "object", "equivalent obligations"),
    ),
    "art28-data-subject-rights": (
        ("data subject rights", "requests from data subjects", "exercise their rights"),
        ("assist", "assistance"),
    ),
    "art28-security-breach-dpia-assistance": (
        ("assist", "assistance", "cooperate", "cooperation"),
        ("security", "breach", "impact assessment", "dpia"),
    ),
    "art28-delete-return": (
        ("delete", "deletion", "return"),
        ("after the end", "after termination", "end of the services", "end of services"),
    ),
    "art28-audit-information": (
        ("audit", "inspection", "inspect"),
        ("demonstrate compliance", "information necessary", "compliance information"),
    ),
    "art33-breach-notification": (
        ("personal data breach", "breach notification"),
        ("notify", "notification", "inform"),
        ("controller",),
    ),
    "art44-49-international-transfers": (
        ("transfer", "transfers"),
        ("appropriate safeguards", "adequacy", "standard contractual clauses", "articles 44", "article 44"),
    ),
}

_ARTICLE_BY_TERM = {
    "gdpr": "art5",
    "personal data": "art28",
    "data subject": "art28",
    "controller": "art28",
    "processor": "art28",
    "processing": "art28",
    "subprocessor": "art28",
    "sub-processor": "art28",
    "breach": "art33",
    "security": "art32",
    "audit": "art28",
    "transfer": "art44-49",
    "deletion": "art28",
    "confidential": "art28",
}


def filter_gdpr_clauses(clauses: Iterable[Dict[str, str]]) -> List[Dict[str, str]]:
    return [
        clause
        for clause in clauses
        if any(term in clause["text"].lower() for term in GDPR_TERMS)
    ]


def matched_gdpr_terms(text: str) -> List[str]:
    lowered = text.lower()
    return [term for term in GDPR_TERMS if term in lowered]


def articles_for_terms(terms: Iterable[str]) -> List[str]:
    return sorted({_ARTICLE_BY_TERM[term] for term in terms if term in _ARTICLE_BY_TERM})


def requirement_status(
    requirement: Dict[str, str], clauses: Iterable[Dict[str, str]]
) -> Dict[str, object]:
    clauses = list(clauses)
    signals = _REQUIREMENT_SIGNALS.get(requirement["id"])
    if signals is None:
        title_words = {
            word.lower()
            for word in re.findall(r"[a-zA-Z]{4,}", requirement.get("short_title", ""))
            if word.lower() not in _STOP_WORDS
        }
        signals = (tuple(title_words),) if title_words else tuple()

    clause_texts = [clause["text"].lower() for clause in clauses]
    signal_matches = [
        any(term in text for text in clause_texts for term in group)
        for group in signals
    ]
    has_topic_signal = bool(signal_matches and signal_matches[0])
    matched_clauses = [
        clause
        for clause in clauses
        if has_topic_signal
        and any(
            term in clause["text"].lower()
            for group, matched in zip(signals, signal_matches)
            if matched
            for term in group
        )
    ]
    if signal_matches and all(signal_matches):
        status = "present"
        reason = (
            "Potentially relevant wording was found for each checklist signal. "
            "Keyword matching cannot confirm whether the clause is legally sufficient."
        )
    elif has_topic_signal:
        status = "partial"
        reason = (
            "Some relevant wording was found, but one or more parts of this "
            "requirement were not detected by the rules-only check."
        )
    else:
        status = "missing"
        reason = (
            "No contract wording matching this checklist requirement was detected "
            "by the rules-only check."
        )
    return {
        "requirement_id": requirement["id"],
        "short_title": requirement["short_title"],
        "status": status,
        "reason": reason,
        "related_article": requirement.get("related_article", ""),
        "gdpr_requirement": requirement.get("description", ""),
        "evidence": "\n\n".join(clause["text"] for clause in matched_clauses[:3])
        if matched_clauses
        else None,
    }
