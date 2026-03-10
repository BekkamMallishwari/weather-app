from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./weatherwise.db"
    
    # JWT
    SECRET_KEY: str = "weatherwise_super_secret_key_change_this_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # OpenWeather API
    OPENWEATHER_API_KEY: str = "YOUR_OPENWEATHER_API_KEY_HERE"
    OPENWEATHER_BASE_URL: str = "https://api.openweathermap.org/data/2.5"
    
    # Grok AI (xAI)
    GROK_API_KEY: str = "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"
    GROK_BASE_URL: str = "https://api.x.ai/v1"
    
    # App
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # Allow extra fields from .env

settings = Settings()

