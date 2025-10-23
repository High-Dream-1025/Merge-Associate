"""Application configuration management"""

from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    DATABASE_URL: str
    DATABASE_URL_SYNC: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Security
    SECRET_KEY: str
    ENCRYPTION_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Amazon Associates API
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    
    # Application
    APP_NAME: str = "Merge Amazon Associates Integration"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8000"
    
    # Background Tasks
    SYNC_ENABLED: bool = True
    SYNC_SCHEDULE_CRON: str = "0 2 * * *"  # Daily at 2 AM
    HISTORICAL_DAYS_IMPORT: int = 90
    
    # Sentry
    SENTRY_DSN: str = ""
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="allow"
    )
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins string into list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Amazon marketplace configuration
AMAZON_MARKETS = {
    "US": {
        "domain": "amazon.com",
        "host": "webservices.amazon.com",
        "region": "us-east-1",
        "currency": "USD",
        "name": "United States"
    },
    "DE": {
        "domain": "amazon.de",
        "host": "webservices.amazon.de",
        "region": "eu-west-1",
        "currency": "EUR",
        "name": "Germany"
    },
    "UK": {
        "domain": "amazon.co.uk",
        "host": "webservices.amazon.co.uk",
        "region": "eu-west-1",
        "currency": "GBP",
        "name": "United Kingdom"
    },
    "FR": {
        "domain": "amazon.fr",
        "host": "webservices.amazon.fr",
        "region": "eu-west-1",
        "currency": "EUR",
        "name": "France"
    },
    "ES": {
        "domain": "amazon.es",
        "host": "webservices.amazon.es",
        "region": "eu-west-1",
        "currency": "EUR",
        "name": "Spain"
    },
    "IT": {
        "domain": "amazon.it",
        "host": "webservices.amazon.it",
        "region": "eu-west-1",
        "currency": "EUR",
        "name": "Italy"
    },
    "CA": {
        "domain": "amazon.ca",
        "host": "webservices.amazon.ca",
        "region": "us-east-1",
        "currency": "CAD",
        "name": "Canada"
    },
    "JP": {
        "domain": "amazon.co.jp",
        "host": "webservices.amazon.co.jp",
        "region": "us-west-2",
        "currency": "JPY",
        "name": "Japan"
    },
}

