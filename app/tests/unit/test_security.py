"""Unit tests for security utilities"""
import pytest
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
)


class TestSecurityUtils:
    """Test cases for security utilities"""

    def test_password_hashing(self):
        """Test password hashing"""
        password = "test_password_123"
        hashed = get_password_hash(password)

        assert hashed != password
        assert len(hashed) > 0

    def test_password_verification(self):
        """Test password verification"""
        password = "test_password_123"
        hashed = get_password_hash(password)

        assert verify_password(password, hashed)
        assert not verify_password("wrong_password", hashed)

    def test_access_token_creation(self):
        """Test access token creation"""
        data = {"sub": "user123", "email": "user@example.com"}
        token = create_access_token(data)

        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

    def test_access_token_decode(self):
        """Test access token decoding"""
        data = {"sub": "user123", "email": "user@example.com"}
        token = create_access_token(data)
        decoded = decode_access_token(token)

        assert decoded is not None
        assert decoded.get("sub") == "user123"
        assert decoded.get("email") == "user@example.com"

    def test_invalid_token_decode(self):
        """Test invalid token returns empty dict"""
        invalid_token = "invalid.token.here"
        decoded = decode_access_token(invalid_token)

        assert decoded == {}

    def test_token_contains_exp(self):
        """Test token contains expiration"""
        data = {"sub": "user123"}
        token = create_access_token(data)
        decoded = decode_access_token(token)

        assert "exp" in decoded
