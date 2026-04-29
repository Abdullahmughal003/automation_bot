"""Canonical Riverstone Advisory problem-pattern taxonomy (aligns with knowledge base ingestion)."""

from typing import TypedDict


class ProblemPatternDefinition(TypedDict):
    pattern: str
    signal: str


# Matches the official 6-pattern table; used by ProblemClassifier + shared with clients if needed.
PROBLEM_PATTERNS_CATALOG: list[ProblemPatternDefinition] = [
    {
        "pattern": "Founder Dependency",
        "signal": (
            "Every tech decision routes through the founder. They want out."
        ),
    },
    {
        "pattern": "Tool Sprawl",
        "signal": "Too many disconnected SaaS tools. Data lives in 14 places.",
    },
    {
        "pattern": "Incident Overload",
        "signal": (
            "Constant firefighting, no engineering hygiene, things keep breaking."
        ),
    },
    {
        "pattern": "Decision Bottlenecks",
        "signal": (
            "Engineering team can't ship without founder approval on every call."
        ),
    },
    {
        "pattern": "Delivery Fragility",
        "signal": "Releases break in production, recovery is manual and slow.",
    },
    {
        "pattern": "Visibility Gaps",
        "signal": (
            "Founder has no idea what the engineering team is actually doing "
            "or building."
        ),
    },
]


def canonical_pattern_names() -> list[str]:
    return [row["pattern"] for row in PROBLEM_PATTERNS_CATALOG]


def pattern_signals_markdown_table() -> str:
    rows = "| Pattern | Signal |\n| :--- | :--- |\n"
    for row in PROBLEM_PATTERNS_CATALOG:
        pat = row["pattern"].replace("|", "\\|")
        sig = row["signal"].replace("|", "\\|")
        rows += f"| **{pat}** | {sig} |\n"
    return rows.strip()


def pattern_catalog_plain() -> str:
    """Dense bullet list for SYSTEM_PROMPT injection."""
    parts = []
    for row in PROBLEM_PATTERNS_CATALOG:
        parts.append(f'• "{row["pattern"]}" — {row["signal"]}')
    return "\n".join(parts)
