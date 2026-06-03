from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # API
    API_KEY_SECRET: str = "change-this-in-production"

    # Groq (get free key from https://console.groq.com)
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"  # or: mixtral-8x7b-32768, llama-3.1-8b-instant

    # MongoDB
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "prompt_firewall"

    # CORS — add your frontend URL here
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "https://your-frontend.vercel.app",
    ]

    # Rate limiting (requests per minute per IP)
    RATE_LIMIT_RPM: int = 30

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
