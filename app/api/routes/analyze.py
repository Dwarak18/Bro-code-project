"""Analysis endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import Analysis, Vulnerability, User
from app.schemas.analysis import AnalysisCreate, AnalysisResponse, AnalysisDetail
from app.services.vulnerability_detector import VulnerabilityDetector
from app.core.logging import get_logger
from datetime import datetime, timezone
from typing import List
import uuid

logger = get_logger(__name__)
router = APIRouter(prefix="/analyze", tags=["analysis"])

detector = VulnerabilityDetector()


def get_current_user(db: Session = Depends(get_db)) -> User:
    """Get current user (placeholder - returns first user or creates one)"""
    user = db.query(User).first()
    if not user:
        # Create default user for testing
        user = User(
            email="test@example.com",
            username="testuser",
            hashed_password="hashed_password",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


@router.post("", response_model=AnalysisDetail, status_code=status.HTTP_201_CREATED)
def analyze_code(
    analysis: AnalysisCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Analyze source code for vulnerabilities

    **Request Body:**
    - `code_content`: Source code to analyze (required)
    - `language`: Programming language (default: python)
    - `filename`: Original filename (optional)

    **Response:**
    - Analysis record with detected vulnerabilities
    """
    try:
        logger.info(f"Analyzing code for user {current_user.id}")

        # Create analysis record
        analysis_id = str(uuid.uuid4())
        db_analysis = Analysis(
            id=analysis_id,
            user_id=current_user.id,
            code_content=analysis.code_content,
            language=analysis.language,
            filename=analysis.filename,
            status="pending",
        )
        db.add(db_analysis)
        db.commit()

        # Run analysis
        try:
            vulnerabilities = detector.analyze_code(
                analysis.code_content, analysis.language
            )

            # Store vulnerabilities
            for vuln_data in vulnerabilities:
                vuln = Vulnerability(
                    analysis_id=analysis_id,
                    vuln_type=vuln_data["vuln_type"],
                    severity=vuln_data["severity"],
                    line_number=vuln_data.get("line_number"),
                    column_number=vuln_data.get("column_number"),
                    message=vuln_data["message"],
                    matched_code=vuln_data.get("matched_code"),
                    rule_id=vuln_data.get("rule_id"),
                )
                db.add(vuln)

            db_analysis.status = "completed"
            db.commit()
            logger.info(f"Analysis {analysis_id} completed with {len(vulnerabilities)} vulnerabilities")

        except Exception as e:
            db_analysis.status = "failed"
            db_analysis.error_message = str(e)
            db.commit()
            logger.error(f"Analysis failed: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Analysis failed: " + str(e),
            )

        # Refresh to get relationships
        db.refresh(db_analysis)
        return db_analysis

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )
