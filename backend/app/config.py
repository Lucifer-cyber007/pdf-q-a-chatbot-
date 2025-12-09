import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings and configuration"""
    
    def __init__(self):
        # Project paths
        self.BASE_DIR = Path(__file__).resolve().parent.parent
        self.DATA_DIR = self.BASE_DIR / "data"
        self.UPLOADS_DIR = self.DATA_DIR / "uploads"
        self.CHROMA_DB_DIR = self.DATA_DIR / "chroma_db"
        
        # API Keys
        self.GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
        
        # Model settings
        self.EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Sentence transformer model
        self.LLM_MODEL = "llama-3.3-70b-versatile"  # Groq model
        
        # RAG settings
        self.CHUNK_SIZE = 500  # Characters per chunk
        self.CHUNK_OVERLAP = 50  # Overlap between chunks
        self.TOP_K_RESULTS = 3  # Number of chunks to retrieve
        
        # LLM settings
        self.TEMPERATURE = 0.3  # Lower = more focused, higher = more creative
        self.MAX_TOKENS = 1000  # Maximum tokens in response
        
        # File upload settings
        self.MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
        self.ALLOWED_EXTENSIONS = {".pdf"}
        
        # Create directories on initialization
        self.create_directories()
    
    def create_directories(self):
        """Create necessary directories if they don't exist"""
        self.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
        self.CHROMA_DB_DIR.mkdir(parents=True, exist_ok=True)
    
    def validate_api_key(self):
        """Validate that API key is configured"""
        if not self.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY not found. Please set it in .env file"
            )
        return True

# Create settings instance
settings = Settings()