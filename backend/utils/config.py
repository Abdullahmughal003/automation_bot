import os
from pathlib import Path

from dotenv import load_dotenv

# Repo root (so OPENAI loads even if uvicorn is started from another cwd)
_REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_REPO_ROOT / ".env")

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME", "Riverstone Leads")
    GOOGLE_SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")
    # Repo-root paths so RAG works no matter which cwd starts uvicorn / workers
    PDF_PATH = str(_REPO_ROOT / "data" / "knowledge_base.pdf")
    CHROMA_DB_PATH = str(_REPO_ROOT / "data" / "chroma_db")
    
    # RAG Settings
    CHUNK_SIZE = 400
    CHUNK_OVERLAP = 100
    TOP_K = 4
    
    # Models
    CHAT_MODEL = "gpt-4o"
    EMBEDDING_MODEL = "text-embedding-3-small"

    # Workflow — Microsoft Bookings "Clarity Call" landing (Path A UX)
    CLARITY_CALL_MICROSOFT_BOOKINGS_URL = (
        os.getenv(
            "CLARITY_CALL_MICROSOFT_BOOKINGS_URL",
            "https://outlook.office365.com/book/Clarity%20Call",
        )
        .strip()
    )

config = Config()
