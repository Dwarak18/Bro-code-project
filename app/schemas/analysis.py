"""Pydantic schemas for analysis"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class AnalysisCreate(BaseModel):
    """Schema for creating an analysis"""

    code_content: str = Field(..., min_length=1, description="Source code to analyze")
    language: str = Field(default="python", description="Programming language")
    filename: Optional[str] = Field(None, description="Original filename")


class AnalysisResponse(BaseModel):
    """Schema for analysis response"""

    id: str
    user_id: int
    filename: Optional[str]
    language: str
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AnalysisDetail(AnalysisResponse):
    """Detailed analysis response with vulnerabilities"""

    vulnerabilities: List["VulnerabilityResponse"] = []

    class Config:
        from_attributes = True


class VulnerabilityCreate(BaseModel):
    """Schema for creating a vulnerability"""

    analysis_id: str
    vuln_type: str
    severity: str
    line_number: Optional[int]
    column_number: Optional[int]
    message: str
    matched_code: Optional[str]
    rule_id: Optional[str]


class VulnerabilityResponse(BaseModel):
    """Schema for vulnerability response"""

    id: int
    vuln_type: str
    severity: str
    line_number: Optional[int]
    column_number: Optional[int]
    message: str
    matched_code: Optional[str]
    rule_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class VulnerabilitySummary(BaseModel):
    """Summary of vulnerabilities in analysis"""

    total: int = 0
    critical: int = 0
    high: int = 0
    medium: int = 0
    low: int = 0
    by_type: dict = {}
