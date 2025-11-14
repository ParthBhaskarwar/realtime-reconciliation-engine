"""
Application configuration.
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings."""
    
    # Database
    DATABASE_URL: str = "sqlite:///./recon_engine.db"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Reconciliation defaults
    DEFAULT_TIMESTAMP_TOLERANCE_SECONDS: int = 2
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

