"""Results endpoints"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import Analysis, Vulnerability
from app.schemas.analysis import AnalysisDetail, VulnerabilitySummary
from app.core.logging import get_logger
from typing import List

logger = get_logger(__name__)
router = APIRouter(prefix="/results", tags=["results"])


@router.get("/{analysis_id}", response_model=AnalysisDetail)
def get_analysis_results(analysis_id: str, db: Session = Depends(get_db)):
    """
    Get analysis results with all detected vulnerabilities

    **Path Parameters:**
    - `analysis_id`: UUID of the analysis

    **Response:**
    - Analysis record with list of vulnerabilities
    """
    try:
        logger.info(f"Fetching results for analysis {analysis_id}")

        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

        if not analysis:
            logger.warning(f"Analysis {analysis_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found",
            )

        return analysis

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching results: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error fetching results",
        )


@router.get("/{analysis_id}/summary", response_model=VulnerabilitySummary)
def get_vulnerability_summary(analysis_id: str, db: Session = Depends(get_db)):
    """
    Get summary statistics of vulnerabilities

    **Path Parameters:**
    - `analysis_id`: UUID of the analysis

    **Response:**
    - Summary of vulnerabilities by severity and type
    """
    try:
        logger.info(f"Generating summary for analysis {analysis_id}")

        analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()

        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analysis not found",
            )

        vulnerabilities = (
            db.query(Vulnerability)
            .filter(Vulnerability.analysis_id == analysis_id)
            .all()
        )

        summary = {
            "total": len(vulnerabilities),
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "by_type": {},
        }

        for vuln in vulnerabilities:
            # Count by severity
            if vuln.severity == "critical":
                summary["critical"] += 1
            elif vuln.severity == "high":
                summary["high"] += 1
            elif vuln.severity == "medium":
                summary["medium"] += 1
            else:
                summary["low"] += 1

            # Count by type
            if vuln.vuln_type not in summary["by_type"]:
                summary["by_type"][vuln.vuln_type] = 0
            summary["by_type"][vuln.vuln_type] += 1

        logger.info(f"Summary: {summary}")
        return summary

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error generating summary",
        )
