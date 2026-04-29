"""Detect requests for Riverstone to build software — requires hard refusal + pivot."""

import re
from typing import Optional

# Exact script from product brief — do not soften.
CANONICAL_DEV_SCOPE_REFUSAL = (
    "We aren't a development shop and don't write production code. Our role is "
    "to sit alongside the founder to solve the strategic leadership gaps that "
    "cause engineering bottlenecks. To see if that's what you need, how is "
    "your technical leadership structured today?"
)


def riverstone_development_offer_requested(text: Optional[str]) -> bool:
    """True if the user expects Riverstone/chat to code, build apps, execute eng delivery, etc."""
    if not text or not isinstance(text, str):
        return False
    m = text.strip().lower()

    # Don't override when user negates (heuristic)
    if re.search(
        r"(?i)(don'?t|do not|won'?t|never)\s+(want|need|expect|ask)\s+.*\b(build|code|develop)\b",
        m,
    ):
        return False

    # Phrase-level (high precision for common hallucination cases)
    if any(
        p in m
        for p in (
            "can you build",
            "could you build",
            "would you build",
            "will you build",
            "can you develop",
            "could you develop",
            "build a mobile app",
            "build an app",
            "build me an app",
            "build my app",
            "build us an app",
            "build the app",
            "create an app for",
            "create a mobile app",
            "write code for",
            "write my code",
            "write the code",
            "implement this for",
            "ship my app",
            "ship the app",
            "you build",
            "riverstone build",
        )
    ):
        return True

    # Regex backstop: “build X” as an ask; “build” + app/mvp/website/code/mobile
    if re.search(
        r"(?i)(can|could|would|will)\s+(you|riverstone|we)\s+build\b",
        m,
    ):
        return True
    if re.search(
        r"(?i)\bbuild\s+(?:me|us|my|our|a|an|the|this|that)\s+(?:a\s+|an\s+)?(?:mobile\s+)?app\b",
        m,
    ):
        return True
    if re.search(
        r"(?i)\b(write|ship|deploy|implement)\s+(?:my|our|the|this|that|a|an)\s+"
        r"(?:mobile\s+)?(?:app|mvp|feature|code|site|website)\b",
        m,
    ):
        return True
    return False
