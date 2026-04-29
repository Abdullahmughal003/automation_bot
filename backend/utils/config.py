import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME", "Riverstone Leads")
    GOOGLE_SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "service_account.json")
    PDF_PATH = "data/knowledge_base.pdf"
    CHROMA_DB_PATH = "data/chroma_db"
    
    # RAG Settings
    CHUNK_SIZE = 400
    CHUNK_OVERLAP = 100
    TOP_K = 4
    
    # Models
    CHAT_MODEL = "gpt-4o"
    EMBEDDING_MODEL = "text-embedding-3-small"

config = Config()
