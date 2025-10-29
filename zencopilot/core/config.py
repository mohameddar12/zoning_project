"""
Application configuration using pydantic-settings
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    # Database
    database_url: str
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "zencopilot"
    db_user: str = "zencopilot"
    db_password: str = "zencopilot"
    
    # Application
    env: str = "local"
    port: int = 8000
    debug: bool = True
    api_host: str = "0.0.0.0"
    
    # PostGIS
    postgis_srid: int = 2898  # Michigan State Plane South (feet)
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    @property
    def is_development(self) -> bool:
        return self.env.lower() in ["local", "development", "dev"]
    
    @property
    def is_production(self) -> bool:
        return self.env.lower() in ["production", "prod"]


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    This ensures we only load .env once
    """
    return Settings()

