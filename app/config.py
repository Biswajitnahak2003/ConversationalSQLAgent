"""Application configuration settings."""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings."""
    
    # API Keys
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "data/ecommerce.db")
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent
    data_dir: Path = base_dir / "data"
    
    # Model settings
    embedding_model: str = "models/text-embedding-004"
    llm_model: str = os.getenv("LLM_MODEL", "gemini-2.0-flash")
    
    # RAG settings
    chunk_size: int = 500
    chunk_overlap: int = 50
    top_k: int = 5
    
    class Config:
        env_file = ".env"


settings = Settings()
