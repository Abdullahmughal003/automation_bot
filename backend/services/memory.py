from typing import List, Dict, Optional
from pydantic import BaseModel, Field
import json
from openai import OpenAI
from backend.utils.config import config

class LeadData(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None
    revenue: Optional[str] = None
    bottleneck: Optional[str] = None
    leadership: Optional[str] = None
    urgency: Optional[str] = None
    problem_pattern: Optional[str] = None
    decision_maker: Optional[bool] = None
    routing_path: Optional[str] = None
    conversation_complete: bool = False
    conversation_saved: bool = False
    incomplete_lead: bool = False

class ConversationMemory:
    def __init__(self):
        self.messages: List[Dict[str, str]] = []
        self.lead_data = LeadData()
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)

    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        if len(self.messages) > 15: # Increased memory a bit
            self.messages = self.messages[-15:]

    def get_history(self) -> List[Dict[str, str]]:
        return self.messages

    def extract_structured_data(self, user_input: str) -> bool:
        """
        Silently update the structured lead data based on the conversation.
        Returns: True if user_input is irrelevant/off-topic.
        """
        prompt = f"""
        Extract structured information from the following user message. 
        Current State: {self.lead_data.model_dump_json()}
        New user message: "{user_input}"
        
        RULES:
        1. Identify any NEW information for:
           - name, email, company
           - industry (Healthcare, Tech-enabled services, SaaS, Other)
           - revenue (under $2M, $2M-$10M, $10M-$50M, $50M+)
           - urgency (this quarter, next 6 months, exploring, no timeline)
           - bottleneck (Biggest tech/engineering bottleneck)
           - leadership (Founder CTO, Dedicated CTO, Fractional CTO, Other)
           - decision_maker (boolean)
        
        2. DETECTION: Is this message completely irrelevant to business/CTO/scaling? (weather, jokes, etc.)
        
        Return ONLY a JSON object:
        {{
            "updates": {{ ... fields to update ... }},
            "is_irrelevant": boolean
        }}
        
        Update ONLY missing fields or fields that have changed significantly. Do NOT overwrite correct data with null.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "system", "content": "You are a specialized data extraction and intent detection agent."}, 
                          {"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            updates = result.get("updates", {})
            is_irrelevant = result.get("is_irrelevant", False)
            
            # Update lead_data with new fields
            for key, value in updates.items():
                if hasattr(self.lead_data, key) and value is not None:
                    setattr(self.lead_data, key, value)
            
            return is_irrelevant
        except Exception as e:
            print(f"Error extracting data: {e}")
            return False

# In-memory store for session-based memory
session_store: Dict[str, ConversationMemory] = {}

def get_memory(session_id: str) -> ConversationMemory:
    if session_id not in session_store:
        session_store[session_id] = ConversationMemory()
    return session_store[session_id]
