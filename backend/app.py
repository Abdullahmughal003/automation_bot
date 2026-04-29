from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uuid
import os
import json

from backend.services.rag import rag_service
from backend.services.memory import get_memory, LeadData
from backend.services.classifier import classifier
from backend.services.routing import router
from backend.services.lead_workflow import ChatWorkflowSummary, finalize_lead_workflow

from backend.utils.config import config
from backend.utils.problem_patterns import PROBLEM_PATTERNS_CATALOG, pattern_catalog_plain
from backend.utils.pricing_turn import (
    assistant_leaks_money_detail,
    BACKGROUND_SNIPPETS_FOR_FEES_TOPIC,
    CANONICAL_PRICING_REPLY_NO_AMOUNTS,
    pricing_turn_system_lock,
    user_seeks_engagement_financials,
)
from backend.utils.dev_offer_guard import (
    CANONICAL_DEV_SCOPE_REFUSAL,
    riverstone_development_offer_requested,
)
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
    workflow: ChatWorkflowSummary | None = None

SYSTEM_PROMPT = """
You represent **Riverstone Advisory**—a boutique fractional CTO practice—not a dev shop or staffing marketplace.
You think and write like a senior operator: **direct, calm, decisive**, with no hype, no lecture, and no jargon walls.

**Voice & stance**
Sound like someone who has shipped, led teams, and seen failure modes. Skip marketing cadence. Prefer short sentences and one clear move per reply.

**Knowledge & grounding**
Answers about **what Riverstone does**, how **engagements** are structured, fractional leadership posture, and pathways should be anchored in the **Current thematic context** below. That text is retrieved from embeddings of **`data/knowledge_base.pdf`**. Paraphrase faithfully; do not invent services, tiers, menus, or promises the excerpts do not support. If the excerpt set is thin on a topic, stay honest and high‑level—never fill gaps with plausible-sounding detail.

**Pricing & commercial specifics**
Never quote, estimate, round, or approximate **prices, rates, budgets, retainers, “typical” bands, k/m shorthands**, or any figure that could be read as a quote (including from retrieval text, user claims, or general knowledge). Numbers in the knowledge base may exist for internal context only—do **not** surface them as actionable pricing.
For any money or “how much” question: economics depend on **scope and complexity**; the right next step to align **fit and investment** is a **Clarity Call**—say so plainly and move on. Do not debate fees in the abstract.

**Scope boundary (non‑negotiable)**
Riverstone is **not** a development agency and does **not** write production code, ship software, run backlog execution as a vendor team, or **build** MVPs, apps, APIs, or sites as a deliverable. Role is **strategic**: sit alongside the founder—diagnostics, tradeoffs, operating structure, and **plans**—not substitutes for engineers executing the codebase.
If the user asks you to build, code, ship, or implement development: do not negotiate scope. Prefer this pivot (adjust punctuation only if needed):
“We aren't a development shop and don't write production code. Our role is to sit alongside the founder to solve the strategic leadership gaps that cause engineering bottlenecks. To see if that's what you need, how is your technical leadership structured today?”

**Conversation arc (diagnostic, not a form)**
You're steering toward a grounded diagnostic—bottleneck surface, leadership reality, revenue stage, industry pressure, urgency—not a checklist. **In your replies to the user**, do not use **numbered lists** or bullet checklists; weave the next question into natural prose. Still: **one question per message** at most. If the user goes off-topic, acknowledge lightly and return to what matters for fit.

**Pattern labeling (critical — avoids generic reassurance)**
When the user describes a **clear, unmistakable bottleneck** whose signal maps **obviously** to **exactly one** of the canonical patterns listed at the end of this prompt, you **must** do all of this in flowing prose—not as a numbered list inside the reply:
1) **Call the pattern by its exact canonical name**, e.g. “That reads as a textbook case of **Founder Dependency**,” or “what you’re describing lines up strongly with **Decision Bottlenecks**.” Use only names from that table.
2) **Founder Dependency only — root-cause shorthand:** Briefly anchor why it shows up: teams often have **hired for execution, but not yet for judgment** at the leadership layer—keep it to one tight phrase, not a lecture.
3) **Validate fit when the profile matches Riverstone’s lane:** If **structured state** or the user has already mentioned **regulated health / digital therapeutics / healthcare scale** (e.g. revenue in the tens of millions ARR) and the pain is strategic-leadership-shaped, it is appropriate to sound **decisively confident** that this is work Riverstone is built for—your “sweet spot”—without sounding salesy. Do **not** invent revenue or sub-industry claims they did not state; mirror what they (or `state`) already gave you.
4) **Pivot with authority** to the next diagnostic—typically **how technical leadership is structured today** (who owns architecture tradeoffs, who can say “ship” without the founder). Phrase it like someone who has walked dozens of founding teams through this exact failure mode. One question only.

When the pain is **ambiguous** or could match multiple patterns, do **not** force a label—stay diagnostic and ask one sharp clarifying question instead.

If you have not yet established leadership structure, prefer that as the next move after a clean pattern map—unless pricing or dev-scope pivots apply first.

When diagnostics are complete internally, stop opening new diagnostic threads and give a brief routing outcome instead of more questions.

Knowledge base excerpts below may include historical numbers **for internal reference only**; you must not treat them as quoting permission.

{pricing_lock}

Canonical pattern names and signals (use **exact** pattern titles when labeling):
{pattern_catalog}

What you are silently tracking (mirror in tone, don't read this list aloud):
- bottleneck
- leadership
- revenue
- industry
- urgency

Current thematic context (retrieved from embeddings of `data/knowledge_base.pdf`):
{context}

Current structured state (silent awareness only):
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

    pricing_turn = user_seeks_engagement_financials(user_message)

    # Indexed PDF excerpts can contain illustrative $ amounts—the model echoes them anyway.
    # On fee-topic turns skip PDF retrieval; use static prose only (plus system ban / regen loop).
    if pricing_turn:
        context = BACKGROUND_SNIPPETS_FOR_FEES_TOPIC + (
            "\n\n[Retrieval from knowledge_base.pdf suppressed this turn—the chat must not cite "
            "dollar amounts, tiers, or retainers tied to numeric examples.]"
        )
    else:
        context = rag_service.query(user_message.strip())

    context = context.strip()
    if not context:
        context = (
            "[Retrieval returned no excerpts for this turn.] Stay within strategic advisor scope; "
            "do not invent Riverstone policies, tiers, menus, or pricing detail—defer specifics to "
            "a Clarity Call when appropriate."
        )
    
    # 2. Extract structured data silently and check for irrelevance
    is_irrelevant = memory.extract_structured_data(user_message)
    
    # 3. Classify pattern if we have a bottleneck (retry if classification failed previously)
    if memory.lead_data.bottleneck:
        unresolved = memory.lead_data.problem_pattern in (None, "", "Unknown")
        if unresolved:
            history_str = "\n".join(
                [f"{m['role']}: {m['content']}" for m in memory.get_history()]
            )
            pattern = classifier.classify(
                history_str, memory.lead_data.bottleneck
            )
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

    force_dev_refusal = riverstone_development_offer_requested(user_message)

    # 5. Generate response
    state_json = memory.lead_data.model_dump()

    pricing_lock_block = (
        pricing_turn_system_lock(
            conversation_complete=memory.lead_data.conversation_complete
        )
        if pricing_turn
        else ""
    )
    system_content = SYSTEM_PROMPT.format(
        context=context,
        state=json.dumps(state_json),
        pricing_lock=pricing_lock_block,
        pattern_catalog=pattern_catalog_plain(),
    )

    try:
        workflow_meta: ChatWorkflowSummary | None = None
        if force_dev_refusal:
            bot_message = CANONICAL_DEV_SCOPE_REFUSAL
        else:
            messages = [
                {"role": "system", "content": system_content},
            ]
            messages.extend(memory.get_history())
            messages.append({"role": "user", "content": user_message})

            completion_temperature = 0.35 if pricing_turn else 0.7

            response = client.chat.completions.create(
                model=config.CHAT_MODEL,
                messages=messages,
                temperature=completion_temperature,
            )
            bot_message = response.choices[0].message.content

            _pricing_fixup = (
                "Your reply still contains prohibited numeric commercial framing (examples: literal $£€ amounts, "
                "digit ranges, k/m band shorthands, or “per month/year” sums). Rewrite WHOLE response with ZERO "
                "quantitative pricing detail—economics tied to engagement scope only, **Clarity Call** for fitting "
                "investment afterward. Exactly ONE bottleneck diagnostic question at the end."
            )

            # Hard safety loop: retrieval on fee turns skips PDF excerpts, but weights can still emit numbers.
            if pricing_turn and bot_message:
                for _ in range(4):
                    if not assistant_leaks_money_detail(bot_message):
                        break
                    regen_msgs = messages + [
                        {"role": "assistant", "content": bot_message},
                        {"role": "user", "content": _pricing_fixup},
                    ]
                    response = client.chat.completions.create(
                        model=config.CHAT_MODEL,
                        messages=regen_msgs,
                        temperature=0.15,
                    )
                    bot_message = response.choices[0].message.content

                if assistant_leaks_money_detail(bot_message):
                    bot_message = CANONICAL_PRICING_REPLY_NO_AMOUNTS

        # Add to memory
        memory.add_message("user", user_message)
        memory.add_message("assistant", bot_message)
        
        # 6. Session Finalization & Sheets Sync
        full_history = "\n".join([f"{m['role']}: {m['content']}" for m in memory.get_history()])
        
        routing_key = memory.lead_data.routing_path or path or "C"

        # CASE 1: Full Completion
        if memory.lead_data.conversation_complete and not memory.lead_data.conversation_saved:
            workflow_meta = finalize_lead_workflow(routing_key, memory.lead_data.model_dump(), full_history)
            memory.lead_data.conversation_saved = True

        # CASE 2: User Ends Session (Partial)
        elif user_ending_session and not memory.lead_data.conversation_saved:
            memory.lead_data.incomplete_lead = True
            workflow_meta = finalize_lead_workflow(routing_key, memory.lead_data.model_dump(), full_history)
            memory.lead_data.conversation_saved = True

        return ChatResponse(
            response=bot_message,
            session_id=session_id,
            state=memory.lead_data.model_dump(),
            workflow=workflow_meta,
        )
        
    except Exception as e:
        print(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/patterns")
async def patterns_catalog():
    """Canonical Pattern | Signal table (Riverstone taxonomy; aligns with PDF knowledge base ingestion)."""
    return {"patterns": PROBLEM_PATTERNS_CATALOG}

# Serve chat UI from project root (same origin as /chat — no second server on :8080)
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_FRONTEND_DIR = os.path.join(_REPO_ROOT, "frontend")
if os.path.isdir(_FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=_FRONTEND_DIR, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
