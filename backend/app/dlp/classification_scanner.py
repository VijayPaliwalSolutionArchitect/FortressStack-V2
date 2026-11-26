"""app/dlp/classification_scanner.py — Defense & Corporate Document Classification Scanner."""

from __future__ import annotations
import re
from typing import Dict, List, Tuple


class ClassificationScanner:
    """Scans text for national security, defense, and trade secret classification markings."""

    PATTERNS = {
        "TOP_SECRET": [
            r"\bTOP\s*SECRET\b",
            r"\bNOFORN\b",
            r"\bSIOP\b",
            r"\bCOMINT\b",
            r"\bORCON\b",
        ],
        "SECRET": [
            r"\bSECRET//REL\b",
            r"\bITAR\s*RESTRICTED\b",
            r"\bEAR99\s*CONTROLLED\b",
            r"\bDEFENSE\s*SECRET\b",
        ],
        "CONFIDENTIAL": [
            r"\bCONFIDENTIAL\b",
            r"\bPROPRIETARY\s*AND\s*CONFIDENTIAL\b",
            r"\bFOR\s*OFFICIAL\s*USE\s*ONLY\b",
            r"\bFOUO\b",
        ],
        "INTERNAL_RESTRICTED": [
            r"\bCOMPANY\s*CONFIDENTIAL\b",
            r"\bRESTRICTED\s*DISTRIBUTION\b",
            r"\bSTRICTLY\s*PRIVATE\b",
        ]
    }

    @classmethod
    def scan(cls, text: str) -> Dict[str, Any]:
        """Scans input text and returns detected classification tier and matched indicators."""
        matches_found: List[str] = []
        highest_tier = "UNCLASSIFIED"

        # Check Top Secret first
        for pattern in cls.PATTERNS["TOP_SECRET"]:
            if re.search(pattern, text, re.IGNORECASE):
                matches_found.append(f"TOP_SECRET ({pattern})")
                highest_tier = "TOP_SECRET"

        if highest_tier != "TOP_SECRET":
            for pattern in cls.PATTERNS["SECRET"]:
                if re.search(pattern, text, re.IGNORECASE):
                    matches_found.append(f"SECRET ({pattern})")
                    highest_tier = "SECRET"

        if highest_tier not in ["TOP_SECRET", "SECRET"]:
            for pattern in cls.PATTERNS["CONFIDENTIAL"]:
                if re.search(pattern, text, re.IGNORECASE):
                    matches_found.append(f"CONFIDENTIAL ({pattern})")
                    highest_tier = "CONFIDENTIAL"

        if highest_tier not in ["TOP_SECRET", "SECRET", "CONFIDENTIAL"]:
            for pattern in cls.PATTERNS["INTERNAL_RESTRICTED"]:
                if re.search(pattern, text, re.IGNORECASE):
                    matches_found.append(f"RESTRICTED ({pattern})")
                    highest_tier = "RESTRICTED"

        return {
            "classification_level": highest_tier,
            "is_classified": highest_tier != "UNCLASSIFIED",
            "matched_indicators": matches_found,
            "requires_airgap_isolation": highest_tier in ["TOP_SECRET", "SECRET", "CONFIDENTIAL"],
        }
