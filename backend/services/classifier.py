from openai import OpenAI
from backend.utils.config import config

class ProblemClassifier:
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.patterns = [
            "Founder Dependency",
            "Tool Sprawl",
            "Incident Overload",
            "Decision Bottlenecks",
            "Delivery Fragility",
            "Visibility Gaps"
        ]

    def classify(self, conversation_history: str, bottleneck: str) -> str:
        prompt = f"""
        Given the following conversation history and technical bottleneck, classify the problem into exactly ONE of these patterns:
        {", ".join(self.patterns)}
        
        Bottleneck: {bottleneck}
        History: {conversation_history}
        
        Return ONLY the pattern name.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}]
            )
            pattern = response.choices[0].message.content.strip()
            if pattern in self.patterns:
                return pattern
            return "Other"
        except Exception as e:
            print(f"Classification error: {e}")
            return "Unknown"

classifier = ProblemClassifier()
