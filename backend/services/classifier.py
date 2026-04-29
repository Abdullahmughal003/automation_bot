from openai import OpenAI
from backend.utils.config import config
from backend.services.rag import rag_service
from backend.utils.problem_patterns import (
    PROBLEM_PATTERNS_CATALOG,
    canonical_pattern_names,
)


class ProblemClassifier:
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.patterns = canonical_pattern_names()

    def _kb_context(self, bottleneck: str, history_snippet: str) -> str:
        """Retrieve grounded snippets from indexed Riverstone Knowledge-Base.pdf (Chroma)."""
        query = (
            f"Operational pain, bottleneck, engineering leadership, scaling: "
            f"{bottleneck}. Conversation context: {history_snippet[:1200]}"
        )
        return rag_service.query(query).strip()

    @staticmethod
    def _normalize_response(raw: str) -> str:
        cleaned = (raw or "").strip().strip('"').strip("'").strip("`")
        if not cleaned:
            return ""
        first_line = cleaned.splitlines()[0].strip()
        canon = canonical_pattern_names()

        for candidate in (first_line, cleaned):
            if candidate in canon:
                return candidate
            low = candidate.lower()
            for name in canon:
                if name.lower() == low:
                    return name

        low = first_line.lower()
        if low == "decision bottleneck":
            return "Decision Bottlenecks"

        return ""

    def classify(self, conversation_history: str, bottleneck: str) -> str:
        kb = self._kb_context(bottleneck, conversation_history)
        kb_block = (
            "---\n**Relevant excerpts (Riverstone Knowledge-Base.pdf / vector store):**\n"
            + kb
            + "\n---"
            if kb
            else ""
        )

        pattern_lines = "\n".join(
            f'- "{row["pattern"]}": canonical signal → {row["signal"]}'
            for row in PROBLEM_PATTERNS_CATALOG
        )

        prompt = f"""You are a classification agent for Riverstone Advisory.

TASK: Assign EXACTLY ONE problem pattern based on the conversation and bottleneck.
Patterns and their authoritative signals:

{pattern_lines}

{kb_block}

Bottleneck (user-stated focal pain):
{bottleneck}

Conversation (recent):
{conversation_history}

RULES:
1. Pick exactly ONE pattern name from this closed set: {", ".join(f'"{p}"' for p in self.patterns)}
2. Use the **signal** descriptions above plus any retrieved knowledge-base excerpts to justify your choice.
3. Prefer the bottleneck text + history; use KB excerpts as supporting grounding only.
4. Output ONLY the pattern name, with no preamble or punctuation (e.g. Founder Dependency).

Return ONLY the pattern name."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
            )
            raw = response.choices[0].message.content or ""
            normalized = self._normalize_response(raw)
            if normalized in self.patterns:
                return normalized
            first = (raw or "").strip().splitlines()[0].strip()
            if first in self.patterns:
                return first
            print(f"Classifier: could not map model output to canon: {raw!r}")
            return "Unknown"
        except Exception as e:
            print(f"Classification error: {e}")
            return "Unknown"

    def patterns_catalog(self):
        """Expose catalog for tooling / diagnostics."""
        return list(PROBLEM_PATTERNS_CATALOG)


classifier = ProblemClassifier()
