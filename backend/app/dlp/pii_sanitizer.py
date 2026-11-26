"""app/dlp/pii_sanitizer.py — Redacts PII, financial identifiers, and private credentials before inference."""

from __future__ import annotations
import re
from typing import Dict, List, Tuple


class PIISanitizer:
    """Pre-inference redaction engine to prevent leakage into weights or local log files."""

    REDACTION_RULES = [
        # US SSN (XXX-XX-XXXX)
        (r"\b\d{3}-\d{2}-\d{4}\b", "[REDACTED_SSN]"),
        # Indian Aadhaar (XXXX XXXX XXXX)
        (r"\b\d{4}\s\d{4}\s\d{4}\b", "[REDACTED_AADHAAR]"),
        # Indian PAN (5 letters, 4 digits, 1 letter)
        (r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", "[REDACTED_PAN]"),
        # Credit Card Numbers (13 to 16 digits)
        (r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|6(?:011|5[0-9]{2})[0-9]{12})\b", "[REDACTED_CREDIT_CARD]"),
        # AWS Access Key ID (AKIA...)
        (r"\b(AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}\b", "[REDACTED_AWS_KEY]"),
        # GitHub Personal Access Token (ghp_... or github_pat_...)
        (r"\b(?:ghp_[0-9a-zA-Z_]{16,}|github_pat_[0-9a-zA-Z_]{16,})\b", "[REDACTED_GITHUB_PAT]"),
        # Private SSH RSA/EC Keys
        (r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----[\s\S]+?-----END (?:RSA |EC )?PRIVATE KEY-----", "[REDACTED_PRIVATE_KEY]"),
    ]

    @classmethod
    def sanitize(cls, text: str) -> Tuple[str, List[str]]:
        """Redacts identified sensitive tokens and returns sanitized text with list of redacted categories."""
        redacted_categories: List[str] = []
        clean = text
        for pattern, replacement in cls.REDACTION_RULES:
            if re.search(pattern, clean):
                category = replacement.strip("[]")
                redacted_categories.append(category)
                clean = re.sub(pattern, replacement, clean)
        return clean, redacted_categories
