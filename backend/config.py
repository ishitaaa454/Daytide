"""
Configuration management for WhatsApp Bot
"""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Twilio Configuration
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_whatsapp_from: str
    twilio_whatsapp_to: str
    
    # LLM Configuration (choose one provider)
    # Option 1: OpenAI
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4-turbo-preview"
    
    # Option 2: Google Gemini (Free tier available)
    gemini_api_key: Optional[str] = None
    
    # Option 3: Hugging Face (Free tier available)
    huggingface_api_key: Optional[str] = None
    huggingface_model: str = "microsoft/DialoGPT-medium"
    
    # LLM Provider to use: "openai", "gemini", "huggingface", or "rule_based"
    llm_provider: str = "rule_based"
    
    # MongoDB Configuration
    mongodb_uri: str
    mongodb_db_name: str = "whatsapp_bot"
    mongodb_tls_allow_invalid_certificates: bool = False
    
    # Application Configuration
    user_name: str = "Ishita"
    user_timezone: str = "America/New_York"
    daily_message_hour: int = 10
    daily_message_minute: int = 30
    webhook_url: Optional[str] = None
    
    # NLP Configuration
    nlp_confidence_threshold: float = 0.3
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

