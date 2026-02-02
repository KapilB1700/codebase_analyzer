"""Application configuration."""

from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path
import os

# Get the project root directory (AI_Analyzer_DocGenerator)
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
UPLOAD_DIR = PROJECT_ROOT / "uploads"

class Settings(BaseSettings):
    """Application settings."""
    
    # Database
    database_url: str
    
    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080
    
    # OpenAI
    openai_api_key: str
    
    # Langfuse
    langfuse_public_key: str
    langfuse_secret_key: str
    langfuse_host: str = "https://cloud.langfuse.com"
    
    # Upload - Use absolute path
    max_upload_size_mb: int = 100
    upload_dir: str = str(UPLOAD_DIR)  # Convert Path to string
    
    # App
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    frontend_url: str = "http://localhost:8501"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    settings = Settings()
    
    # Ensure upload directory exists
    os.makedirs(settings.upload_dir, exist_ok=True)
    
    return settings

settings = get_settings()