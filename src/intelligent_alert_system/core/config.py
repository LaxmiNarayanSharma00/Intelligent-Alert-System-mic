# File: src/intelligent_alert_system/core/config.py

import os
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "Intelligent Alert Escalation System"
    API_V1_STR: str = "/api/v1"

    # --- Database Configuration ---
    # Example: "postgresql://user:password@localhost:5432/alert_db"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./test.db")

    # --- Redis Configuration (for Caching & Celery) ---
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = os.getenv("REDIS_PORT", 6379)
    
    # --- (Req 1: Authentication) ---
    # We will add JWT secrets here later
    # SECRET_KEY: str = "your_secret_key"
    # ALGORITHM: str = "HS256"
    # ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        case_sensitive = True

# Use lru_cache to create a singleton settings object
@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()