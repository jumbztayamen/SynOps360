"""
SynOPS360 API - Configuration Module
"""
from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    # Application
    app_name: str = "SynOPS360 API"
    app_version: str = "1.0.0"
    api_env: str = "development"
    debug: bool = True
    
    # Database
    database_url: str = "postgresql://syn360user:syn360pass@localhost:5432/syn360"
    
    # Authentication
    jwt_secret: str = "dev_jwt_secret_change_in_production"
    refresh_secret: str = "dev_refresh_secret_change_in_production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    
    # CORS
    cors_origins: str = "http://localhost:3000"
    
    # Rate Limiting
    rate_limit_login_attempts: int = 5
    rate_limit_login_window_seconds: int = 300
    
    # Demo Mode
    demo_mode: bool = True
    
    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str) -> str:
        return v
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.api_env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
