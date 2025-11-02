"""
Configuration Settings
Centralized configuration management following best practices
"""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:
    """Application settings with validation"""

    # API Configuration
    PERPLEXITY_API_KEY: str = os.getenv("PERPLEXITY_API_KEY", "")
    PERPLEXITY_BASE_URL: str = "https://api.perplexity.ai"

    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    # CORS Configuration
    ALLOWED_ORIGINS: List[str] = os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:3000"
    ).split(",")

    # Request Limits
    MAX_SCHEMA_SIZE: int = 50000  # characters
    MAX_QUESTION_LENGTH: int = 500  # characters
    REQUEST_TIMEOUT: int = 30  # seconds

    # Model Configuration
    PERPLEXITY_MODEL: str = "sonar-pro"
    MAX_TOKENS: int = 2000
    TEMPERATURE: float = 0.2

    @classmethod
    def validate(cls) -> bool:
        """Validate required settings"""
        if not cls.PERPLEXITY_API_KEY:
            raise ValueError("PERPLEXITY_API_KEY is required")
        return True


# Global settings instance
settings = Settings()
