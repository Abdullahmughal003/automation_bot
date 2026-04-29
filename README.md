# Riverstone Advisory: Senior Fractional CTO Chatbot

A production-level Conversational AI and Lead Qualification system built with **FastAPI**, **LangChain**, and **OpenAI**. The chatbot simulates a senior fractional CTO, conducting structured diagnostic conversations to qualify leads and route them into specific strategic paths.

## 🚀 Key Features

### 1. Human-Like Senior Persona
- **Strict Conversational Rules**: Asks only ONE question at a time to maintain a natural flow.
- **Experienced Tone**: Direct, calm, and "operator-style" communication (no buzzwords or sales pitches).
- **Intelligent Redirection**: Detects irrelevant/off-topic queries (weather, jokes, etc.) and politely redirects back to the diagnostic flow.

### 2. Knowledge-Based RAG System
- **PDF Ingestion**: Automatic extraction and chunking of the `Riverstone Knowledge-Base.pdf`.
- **Vector Storage**: Uses **ChromaDB** for persistent semantic search.
- **Grounded Responses**: Every answer is grounded in the provided knowledge base to prevent hallucinations.

### 3. Progressive Lead Qualification
- **Live JSON State**: Tracks a 13-field state progressively throughout the session.
- **Silent Extraction**: Uses LLM-based extraction to update fields like Industry, Revenue, and Leadership structure without repeating questions.
- **Problem Classification**: Uses AI to categorize user bottlenecks into 6 strategic patterns:
  - Founder Dependency
  - Tool Sprawl
  - Incident Overload
  - Decision Bottlenecks
  - Delivery Fragility
  - Visibility Gaps

### 4. Smart Lead Routing & Data Persistence
- **Condition-Based Routing**:
  - **Path A (Qualified)**: Leads meeting decision-maker status, revenue (≥$2M), and target industry criteria.
  - **Path B (Nurture)**: High-potential leads needing more follow-up.
  - **Path C (Disqualified)**: Out-of-profile queries.
- **Automated Data Organization**: Automatically routes leads into separate worksheets (`Qualified`, `Nurture`, `Disqualified`) within a single Google Sheet.
- **Conditional Sync**: Only writes to Google Sheets upon conversation completion or session exit.

---

## 🛠 Tech Stack

- **Backend**: FastAPI (Python)
- **AI/LLM**: OpenAI GPT-4o (Chat), GPT-4o-mini (Extraction), text-embedding-3-small (Embeddings)
- **Orchestration**: LangChain (Text Splitters, Vector DB abstraction)
- **Database**: ChromaDB (Vector Store)
- **Integration**: Google Sheets API (via gspread)
- **Frontend**: Vanilla HTML5, CSS3 (Modern Dark Mode), and JavaScript (ES6+)

---

## 📂 Project Structure

```text
├── backend/
│   ├── app.py              # FastAPI main loop & session logic
│   ├── services/
│   │   ├── rag.py          # PDF processing & retrieval
│   │   ├── memory.py       # State tracking & progressive extraction
│   │   ├── routing.py      # Lead Path A/B/C logic
│   │   ├── sheets.py       # Google Sheets multi-worksheet service
│   │   ├── classifier.py   # Problem pattern identification
│   │   └── embeddings.py   # OpenAI embedding service
│   └── utils/
│       └── config.py       # Environment configuration manager
├── data/
│   ├── knowledge_base.pdf  # Source knowledge base
│   └── chroma_db/          # Persistent vector database
├── frontend/
│   ├── index.html          # Clean, premium Chat UI
│   ├── style.css           # Modern dark-mode styling
│   └── script.js           # Session and API integration
├── .env                    # API Keys and Environment Variables
└── requirements.txt        # Project dependencies
```

---

## ⚙️ Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone <repo-url>
   cd Legacy-AI
   ```

2. **Set up Virtual Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Create a `.env` file with:
   ```text
   OPENAI_API_KEY=your_key_here
   GOOGLE_SHEET_NAME=Riverstone Leads
   ```

4. **Connect Google Sheets**:
   - Place your `service_account.json` in the root.
   - Enable **Google Sheets API** and **Google Drive API** in Google Cloud Console.
   - Share your sheet with the client email from the JSON file.

5. **Run the Application**:
   ```bash
   # In one terminal
   PYTHONPATH=. ./venv/bin/python backend/app.py
   
   # Open frontend/index.html in a browser
   ```

---

## 📊 Worksheet Schema (11 Variables)
The system populates these variables in every sheet:
`Timestamp`, `Name`, `Email`, `Company`, `Industry`, `Revenue`, `Bottleneck`, `Leadership`, `Urgency`, `Problem Pattern`, `Decision Maker`.
