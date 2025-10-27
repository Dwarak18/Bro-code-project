"""SQLAlchemy models for vulnerability analysis"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.db.base import Base
import uuid


class User(Base):
    """User model"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    analyses = relationship("Analysis", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"


class Analysis(Base):
    """Analysis model for storing code analysis metadata"""

    __tablename__ = "analyses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    code_content = Column(Text, nullable=False)
    language = Column(String(50), default="python")
    filename = Column(String(255), nullable=True)
    status = Column(String(50), default="completed")  # completed, failed, pending
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    user = relationship("User", back_populates="analyses")
    vulnerabilities = relationship(
        "Vulnerability", back_populates="analysis", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Analysis(id={self.id}, user_id={self.user_id}, status={self.status})>"


class Vulnerability(Base):
    """Vulnerability model for storing detected vulnerabilities"""

    __tablename__ = "vulnerabilities"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(String(36), ForeignKey("analyses.id"), nullable=False)
    vuln_type = Column(
        String(50), nullable=False
    )  # sql_injection, xss, csrf, etc.
    severity = Column(String(50), nullable=False)  # critical, high, medium, low
    line_number = Column(Integer, nullable=True)
    column_number = Column(Integer, nullable=True)
    message = Column(Text, nullable=False)
    matched_code = Column(Text, nullable=True)
    rule_id = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    analysis = relationship("Analysis", back_populates="vulnerabilities")

    def __repr__(self):
        return f"<Vulnerability(id={self.id}, type={self.vuln_type}, severity={self.severity})>"
