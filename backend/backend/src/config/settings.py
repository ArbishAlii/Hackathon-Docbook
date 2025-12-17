"""
Configuration module for RAG Chatbot
Manages environment variables and configuration settings
"""
import os
from pydantic import BaseSettings
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    # Database settings
    neon_db_url: str = os.getenv("NEON_DB_URL", "")
    
    # Qdrant settings
    qdrant_url: str = os.getenv("QDRANT_URL", "")
    qdrant_api_key: str = os.getenv("QDRANT_API_KEY", "")
    
    # API Keys
    cohere_api_key: str = os.getenv("COHERE_API_KEY", "")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # Application settings
    app_name: str = "RAG Chatbot"
    app_version: str = "0.1.0"
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Service settings
    default_response_timeout: int = 30  # seconds
    max_query_length: int = 1000  # characters
    max_selected_text_length: int = 5000  # characters
    
    # Response settings
    max_response_length: int = 1000  # characters
    default_similarity_threshold: float = 0.5
    
    # Session settings
    session_expiration_hours: int = 24
    
    class Config:
        env_file = ".env"


# Create a global settings instance
settings = Settings()


def validate_config():
    """Validate that all required configuration values are present"""
    errors = []
    
    if not settings.neon_db_url:
        errors.append("NEON_DB_URL is required")
    
    if not settings.qdrant_url:
        errors.append("QDRANT_URL is required")
    
    if not settings.qdrant_api_key:
        errors.append("QDRANT_API_KEY is required")
    
    if not settings.cohere_api_key:
        errors.append("COHERE_API_KEY is required")
    
    if not settings.openai_api_key:
        errors.append("OPENAI_API_KEY is required")
    
    if errors:
        raise ValueError(f"Missing required configuration values: {', '.join(errors)}")
    
    print("All required configuration values are present")