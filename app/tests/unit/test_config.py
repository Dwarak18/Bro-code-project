"""Unit tests for configuration"""
import pytest
from app.core.config import settings


class TestConfiguration:
    """Test cases for application configuration"""

    def test_settings_loaded(self):
        """Test settings are loaded"""
        assert settings is not None
        assert settings.app_name is not None

    def test_database_url_configured(self):
        """Test database URL is configured"""
        assert settings.database_url is not None
        assert "postgresql" in settings.database_url or "sqlite" in settings.database_url

    def test_secret_key_configured(self):
        """Test secret key is configured"""
        assert settings.secret_key is not None
        assert len(settings.secret_key) >= 32

    def test_api_version(self):
        """Test API version is set"""
        assert settings.api_v1_str == "/api/v1"
