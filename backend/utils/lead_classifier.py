"""LLM analysis of conversation transcripts → five extracted fields + one problem pattern."""

from __future__ import annotations


from openai import OpenAI

from backend.utils.config import config
from backend.utils.problem_patterns import canonical_pattern_names, PROBLEM_PATTERNS_CATALOG

_client = OpenAI(api_key=config.OPENAI_API_KEY)


class LeadClassificationResult(TypedDict):
    """Structured output from :func:`classifyLead`."""

    tech_bottleneck: str
    leadership_structure: str
    revenue_stage: str
    industry: str
    urgency: str
    pattern: str


def _pattern_catalog_prompt_block() -> str:
    rows = []
    for row in PROBLEM_PATTERNS_CATALOG:
        rows.append(f'- "{row["pattern"]}": {row["signal"]}')
    return "\n".join(rows)


def _normalize_pattern(raw: str) -> str:
    """Map free-form LLM pattern text to exactly one canonical name."""
    if not raw or not isinstance(raw, str):
        return ""
    cleaned = raw.strip().strip('"').strip("'").strip("`")
    if not cleaned:
        return ""
    canon = canonical_pattern_names()

    first_line = cleaned.splitlines()[0].strip()
    for candidate in (first_line, cleaned):
        if candidate in canon:
            return candidate
        low = candidate.lower()
        for name in canon:
            if name.lower() == low:
                return name

    if first_line.lower() == "decision bottleneck":
        return "Decision Bottlenecks"
    return ""


_FALLBACK_EMPTY: LeadClassificationResult = {
    "tech_bottleneck": "",
    "leadership_structure": "",
    "revenue_stage": "",
    "industry": "",
    "urgency": "",
    "pattern": "Unknown",
}


def classifyLead(transcript: str | None) -> LeadClassificationResult:
    """
    Analyze a conversation transcript via an LLM call.

    1. Extract: tech bottleneck, leadership structure, revenue stage, industry, urgency.
    2. Classify exactly ONE pattern from Riverstone's six canonical taxonomy.

    Returns a JSON-serializable dict (see :class:`LeadClassificationResult`).
    """
    raw = (transcript or "").strip()
    if not raw:
        return dict(_FALLBACK_EMPTY)

    patterns_joined = ", ".join(f'"{p}"' for p in canonical_pattern_names())

    user_instructions = f"""Analyze this advisory conversation transcript about a founder-facing lead chat.

TASK A — Extract (use empty string "", not null, only if genuinely absent):

1. tech_bottleneck — the main engineering / scaling / technical pain expressed.
2. leadership_structure — who owns tech decisions, CTO or ICs, outsource vs hire, gaps.
3. revenue_stage — e.g. pre-revenue, early revenue, scaling, plateau (short phrase).
4. industry — sector or niche as stated or inferable.
5. urgency — timeline or pressure expressed (soon, blocker, exploratory, crisis, etc.).

TASK B — Classify Pattern (exactly ONE from this closed set):
{patterns_joined}

Pattern reference:
{_pattern_catalog_prompt_block()}

Return a JSON object with EXACTLY these keys — all six values must be JSON strings:

- tech_bottleneck
- leadership_structure  
- revenue_stage
- industry
- urgency  
- pattern  (exactly ONE of {patterns_joined})

RULES:
- Pick exactly ONE pattern name for "pattern" — spell it exactly as listed above.
- If the transcript is ambiguous, infer best-effort summaries; use "" only when unknowable.

TRANSCRIPT:

{raw}
"""

    try:
        response = _client.chat.completions.create(
            model=config.CHAT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a deterministic extraction and classification assistant for "
                        "Riverstone Advisory (fractional CTO). Output ONLY valid JSON, no markdown."
                    ),
                },
                {"role": "user", "content": user_instructions},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        text = (response.choices[0].message.content or "").strip()
    except Exception as e:
        print(f"classifyLead API error: {e}")
        return dict(_FALLBACK_EMPTY)

    parsed: dict | None = None
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        brace = text.find("{")
        end = text.rfind("}")
        if brace != -1 and end > brace:
            try:
                parsed = json.loads(text[brace : end + 1])
            except json.JSONDecodeError:
                return dict(_FALLBACK_EMPTY)
        else:
            return dict(_FALLBACK_EMPTY)

    if not isinstance(parsed, dict):
        return dict(_FALLBACK_EMPTY)

    def pick(*keys: str) -> str:
        for k in keys:
            v = parsed.get(k)
            if v is None:
                continue
            if isinstance(v, (dict, list)):
                return json.dumps(v, ensure_ascii=False)
            s = str(v).strip()
            if s.lower() == "null":
                continue
            return s
        return ""

    out: LeadClassificationResult = {
        "tech_bottleneck": pick("tech_bottleneck", "techBottleneck", "bottleneck"),
        "leadership_structure": pick(
            "leadership_structure", "leadershipStructure", "leadership"
        ),
        "revenue_stage": pick("revenue_stage", "revenueStage"),
        "industry": pick("industry"),
        "urgency": pick("urgency"),
        "pattern": _normalize_pattern(pick("pattern")),
    }

    canon = canonical_pattern_names()
    if out["pattern"] not in canon:
        fixed = _normalize_pattern(out["pattern"])
        out["pattern"] = fixed if fixed in canon else "Unknown"

    return out


# Alias for PEP8 callers
classify_lead = classifyLead
