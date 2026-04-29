"""Detect pricing/fee questions, retrieval framing, output safety."""

import re
from typing import Optional


_PRICING_CUES = (
    "price",
    "pricing",
    "cost ",
    "costs",
    "cost?",
    "how much",
    "fee",
    "fees",
    "budget",
    "quote",
    "quoted",
    "retainer",
    "hourly",
    "day rate",
    "investment ",
    " invest ",
    "$",
    "£",
    "€",
    "usd",
)

_AMOUNT_LIKE = re.compile(
    r"(?i)(?:\$|£|€|usd\b)\s*\d|\b\d+[,\']\d*\s*[KkMm]|\b\d+\s*[KkMm]?\s*([-–])\s*\$?\s*\d+"
)


def user_seeks_engagement_financials(message: Optional[str]) -> bool:
    if not message or not isinstance(message, str):
        return False
    m = message.strip().lower()
    if any(
        q in m
        for q in ("how much ", "what does it ", "charge ", "rates ", "cheaper", "expensive")
    ):
        return True
    if any(q in m for q in ("rate ", "rates ")) and any(
        x in m for x in ("your", "hourly", "project", "engagement")
    ):
        return True
    for cue in _PRICING_CUES:
        if cue in m:
            return True
    if _AMOUNT_LIKE.search(message):
        return True
    return False


_REPLY_HAS_FORBIDDEN_MONEY_DETAIL = re.compile(
    r"(?i)(\$\s*[\d,]+|£\s*[\d,]+|€\s*[\d,]+|\bUSD\s*\$?\s*[\d,]+)"
)


_REPLY_HAS_RANGE_IDS = re.compile(
    r"(?i)(\b\d+\s*[KkMm]?\s*[-–]\s*\$?\s*\d+|\bbetween\s+\$?\s*\d+|\$\s*\d+\s+[KkMm]?\s*to\b|\b\d+\s+to\s+\$?\s*\d+|\b(?:from|typically|ranges?)\b[^.]{0,80}\$\s*[\d,]+)"
)

_SHORT_K_AMOUNT = re.compile(
    r"(?i)(\b\d{1,4}[kKmM]\s*(?:/\s*|(?:\s+|/)(?:mo|month|yr|year)\b|(?:\s+per\b)))"
)


def assistant_leaks_money_detail(text: Optional[str]) -> bool:
    if not text:
        return False
    if _REPLY_HAS_FORBIDDEN_MONEY_DETAIL.search(text):
        return True
    if _REPLY_HAS_RANGE_IDS.search(text):
        return True
    if _SHORT_K_AMOUNT.search(text):
        return True
    return False


CANONICAL_PRICING_REPLY_NO_AMOUNTS = (
    "Our pricing is entirely dependent on the scope and complexity of the engagement. Because we focus on "
    "strategic leadership rather than hourly tasks, the best way to determine the investment level is through "
    "a Clarity Call. To prepare for that, can you tell me a bit more about your current revenue stage?"
)


def pricing_turn_system_lock(*, conversation_complete: bool = False) -> str:
    """Augment system prompt ONLY when user message triggers pricing-topic handling."""

    pivot = (
        "4) PIVOT: End with ONE diagnostic question gathering context—for example: "
        "“To give you something accurate later—what’s the single biggest tech bottleneck your team faces right now?” "
        "(You may shorten wording; ONE question only.)"
    )
    if conversation_complete:
        pivot = (
            "4) CLOSE‑LOOP: Diagnostics are materially complete—do NOT start a new bottleneck diagnostic thread. "
            "Re‑anchor to the Clarity Call for investment precision; keep this response tight."
        )

    return f"""

### ACTIVE: PRICING / FEES QUESTION — OVERRIDING RULES THIS TURN
1) HARD BAN: Do not mention dollar amounts, bands, hourly figures, placeholders, ROI numbers, fuzzy “figures” implying money—even if excerpts below accidentally contain illustrative numbers—ignore aloud.

2) CANONICAL ANSWER (required substance): Explain that economics depend entirely on engagement **scope** (surface area, risk, timeline, urgency, accountability) and that the **Clarity Call** is the proper venue to align fit and investment level coherently.

3) TONE: Senior operator—not defensive salesperson—prioritize fit/outcomes over abstract fee haggling.

{pivot}
"""


BACKGROUND_SNIPPETS_FOR_FEES_TOPIC = """Engagement framing (do not cite dollar figures):

Pricing and investment depend entirely on scope, risk surface, urgency, and what “good” looks like on delivery—not on fixed menu prices here. Discussing placement and investment appropriately happens on the **Clarity Call**, after fit and situation are clearer.

Operational stance: value fit over fee negotiation in abstract; steer back into diagnosis so subsequent conversation is substantive."""
