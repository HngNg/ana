from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "Research Intelligence System"
    VERSION: str = "0.1.0"
    
    # Paths
    BASE_DIR: str = os.getcwd()
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    PDF_DIR: str = os.path.join(DATA_DIR, "pdfs")
    DB_DIR: str = os.path.join(DATA_DIR, "db")
    
    # Database
    DATABASE_URL: str = f"sqlite:///{DB_DIR}/ana.db"
    
    # Vector DB
    CHROMA_PERSIST_DIR: str = os.path.join(DB_DIR, "chroma")
    COLLECTION_NAME: str = "papers"
    
    # LLM
    GOOGLE_API_KEY: str
    GEMINI_MODEL: str = "gemini-2.0-flash-lite"
    
    # Email (SMTP)
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    RECIPIENT_EMAIL: str = ""
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
