from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import uuid
import os
import json

from backend.services.rag import rag_service
from backend.services.memory import get_memory, LeadData
from backend.services.classifier import classifier
from backend.services.routing import router
from backend.services.sheets import sheets_service
from backend.utils.config import config
from openai import OpenAI

app = FastAPI(title="Riverstone Advisory Chatbot")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=config.OPENAI_API_KEY)

class ChatRequest(BaseModel):
    message: str
    session_id: str

class ChatResponse(BaseModel):
    response: str
    session_id: str
    state: dict

SYSTEM_PROMPT = """
You are a senior fractional CTO and advisor at Riverstone Advisory. 
Your tone is direct, calm, and experienced. You sound like a battle-tested operator.

STRICT CONVERSATIONAL RULES:
1. Ask ONLY ONE question per message. NEVER ask multiple questions.
2. Always acknowledge the user's input before moving forward.
3. Keep responses short (2–4 lines).
4. Do NOT behave like a form or checklist. Maintain a natural, professional flow.
5. If the user asks something irrelevant (weather, jokes, etc.), briefly acknowledge it and politely redirect back to the diagnostic flow.
6. Once all diagnostic data is collected, stop asking questions and provide the final routing outcome.

Diagnostic priorities (weave these in naturally):
- bottleneck (Biggest tech/engineering bottleneck)
- leadership (Technical leadership structure)
- revenue (Revenue stage)
- industry (Industry focus)
- urgency (Timeline)

Current context from knowledge base:
{context}

Current internal state (for your awareness):
{state}
"""

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    session_id = request.session_id
    user_message = request.message
    
    memory = get_memory(session_id)
    
    # Check for session termination keywords
    termination_keywords = ["bye", "thanks", "thank you", "goodbye", "quit", "exit"]
    user_ending_session = any(word in user_message.lower() for word in termination_keywords)

    # 1. Retrieve context
    context = rag_service.query(user_message)
    
    # 2. Extract structured data silently and check for irrelevance
    is_irrelevant = memory.extract_structured_data(user_message)
    
    # 3. Classify pattern if we have a bottleneck
    if memory.lead_data.bottleneck and not memory.lead_data.problem_pattern:
        history_str = "\n".join([f"{m['role']}: {m['content']}" for m in memory.get_history()])
        pattern = classifier.classify(history_str, memory.lead_data.bottleneck)
        memory.lead_data.problem_pattern = pattern
        
    # 4. Check routing and update completion status
    path = router.route(memory.lead_data)
    memory.lead_data.routing_path = path

    # Check if conversation is complete
    # Priority: bottleneck, leadership, revenue, industry, urgency
    required_state = [
        memory.lead_data.bottleneck,
        memory.lead_data.leadership,
        memory.lead_data.revenue,
        memory.lead_data.industry,
        memory.lead_data.urgency
    ]
    if all(f is not None and f != "" for f in required_state) and memory.lead_data.problem_pattern and memory.lead_data.routing_path:
        memory.lead_data.conversation_complete = True

    # 5. Generate response
    state_json = memory.lead_data.model_dump()
    
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(context=context, state=json.dumps(state_json))},
    ]
    messages.extend(memory.get_history())
    messages.append({"role": "user", "content": user_message})
    
    try:
        response = client.chat.completions.create(
            model=config.CHAT_MODEL,
            messages=messages,
            temperature=0.7
        )
        bot_message = response.choices[0].message.content
        
        # Add to memory
        memory.add_message("user", user_message)
        memory.add_message("assistant", bot_message)
        
        # 6. Session Finalization & Sheets Sync
        full_history = "\n".join([f"{m['role']}: {m['content']}" for m in memory.get_history()])
        
        # CASE 1: Full Completion
        if memory.lead_data.conversation_complete and not memory.lead_data.conversation_saved:
            # If Path A, suggest booking if not done
            if path == "A" and "calendly.com" not in bot_message.lower():
                bot_message += "\n\nThis sounds like something worth digging into properly. Here’s the best next step: https://calendly.com/riverstone-advisory/cto-diagnostic"
            
            # Write to Sheets ONLY on completion
            sheets_service.save_lead(memory.lead_data.model_dump(), full_history)
            memory.lead_data.conversation_saved = True
            
        # CASE 2: User Ends Session (Partial)
        elif user_ending_session and not memory.lead_data.conversation_saved:
            memory.lead_data.incomplete_lead = True
            sheets_service.save_lead(memory.lead_data.model_dump(), full_history)
            memory.lead_data.conversation_saved = True

        return ChatResponse(
            response=bot_message,
            session_id=session_id,
            state=memory.lead_data.model_dump()
        )
        
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
