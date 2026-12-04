import re

PII_PATTERNS = {
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "PHONE": r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b",
    "AADHAAR": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b",
}


def scrub_pii(text: str) -> tuple[str, int]:
    """
    Redacts common PII (emails, phone numbers, Aadhaar, PAN) from text.
    Returns a tuple of (scrubbed_text, total_redactions_count).
    """
    if not text:
        return text, 0

    scrubbed = text
    redaction_count = 0

    for label, pattern in PII_PATTERNS.items():
        scrubbed, count = re.subn(pattern, f"[REDACTED_{label}]", scrubbed)
        redaction_count += count

    return scrubbed, redaction_count