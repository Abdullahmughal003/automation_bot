import os
import PyPDF2
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from backend.utils.config import config


def _kb_pdf_exists() -> bool:
    return os.path.isfile(config.PDF_PATH)


class RAGService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=config.OPENAI_API_KEY,
            model=config.EMBEDDING_MODEL
        )
        self.vector_db = None
        self.load_db()

    def load_db(self):
        if os.path.exists(config.CHROMA_DB_PATH) and os.listdir(config.CHROMA_DB_PATH):
            self.vector_db = Chroma(
                persist_directory=config.CHROMA_DB_PATH,
                embedding_function=self.embeddings
            )
        else:
            self.initialize_db()

    def extract_text_from_pdf(self, pdf_path):
        text = ""
        try:
            with open(pdf_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error extracting PDF: {e}")
        return text

    def initialize_db(self):
        print("Initializing Vector Database...")
        if not _kb_pdf_exists():
            print(
                f"WARNING: knowledge base PDF missing at {config.PDF_PATH!r}; "
                "place `data/knowledge_base.pdf` at the repo root, then restart."
            )
            return
        print(f"Loading text from knowledge base PDF: {config.PDF_PATH}")
        text = self.extract_text_from_pdf(config.PDF_PATH)
        if not text:
            print("No text extracted from PDF!")
            return

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            separators=["\n\n", "\n", " ", ""]
        )
        chunks = text_splitter.split_text(text)
        
        if not os.path.exists(config.CHROMA_DB_PATH):
            os.makedirs(config.CHROMA_DB_PATH)
            
        self.vector_db = Chroma.from_texts(
            texts=chunks,
            embedding=self.embeddings,
            persist_directory=config.CHROMA_DB_PATH
        )
        print(f"Vector Database Initialized with {len(chunks)} chunks.")

    def query(self, text, top_k=None):
        if top_k is None:
            top_k = config.TOP_K
        if not self.vector_db:
            return ""
        try:
            results = self.vector_db.similarity_search(text, k=top_k)
            return "\n\n".join([doc.page_content for doc in results])
        except Exception as e:
            print(f"Error querying ChromaDB: {e}")
            return ""


# Initialize global instance
# Note: This will build the DB on import if it doesn't exist
rag_service = RAGService()
