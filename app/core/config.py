"""Application configuration"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # App
    app_name: str = "Vulnerability Analyzer"
    app_version: str = "0.1.0"
    debug: bool = True
    api_v1_str: str = "/api/v1"

    # Database
    database_url: str = "postgresql://analyzer:password@localhost:5432/vulnerabilities"

    # Security
    secret_key: str = "change-me-in-production-minimum-32-characters"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Semgrep
    semgrep_timeout: int = 300
    semgrep_rules_path: str = "./semgrep_rules"

    # Logging
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
