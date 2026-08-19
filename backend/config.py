"""Application configuration loaded from environment variables."""
import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    APP_ENV = os.getenv("APP_ENV", "local")

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    CHAT_MODEL = os.getenv("CHAT_MODEL", "gpt-4o")
    IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gpt-image-1")

    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5500")

    EMAIL_API_KEY = os.getenv("EMAIL_API_KEY", "")
    EMAIL_FROM = os.getenv("EMAIL_FROM", "orders@oshratcakes.co.il")

    SECRET_KEY = os.getenv("SECRET_KEY", "")

    @classmethod
    def cors_origins(cls):
        return [origin.strip() for origin in cls.FRONTEND_URL.split(",") if origin.strip()]
