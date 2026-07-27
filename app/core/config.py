"""Core configuration settings."""
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME: str = "SmartHotel - Premium Hotel Booking"
    APP_VERSION: str = "1.0.0"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "smarthotel-secret-key-2024-production-ready")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./smarthotel.db")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

settings = Settings()
