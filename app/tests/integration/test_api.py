"""Integration tests for API endpoints"""
import pytest
import json
from fastapi.testclient import TestClient


class TestAnalyzeEndpoint:
    """Test cases for /analyze endpoint"""

    def test_analyze_endpoint_exists(self, client: TestClient):
        """Test analyze endpoint exists"""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_analyze_python_code(self, client: TestClient, sample_python_code: str):
        """Test analyzing Python code"""
        payload = {
            "code_content": sample_python_code,
            "language": "python",
            "filename": "test.py",
        }

        response = client.post("/api/v1/analyze", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert "user_id" in data
        assert "status" in data
        assert data["status"] in ["completed", "pending"]

    def test_analyze_javascript_code(self, client: TestClient, sample_javascript_code: str):
        """Test analyzing JavaScript code"""
        payload = {
            "code_content": sample_javascript_code,
            "language": "javascript",
            "filename": "test.js",
        }

        response = client.post("/api/v1/analyze", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["language"] == "javascript"

    def test_analyze_missing_code(self, client: TestClient):
        """Test analyze endpoint with missing code"""
        payload = {"language": "python"}

        response = client.post("/api/v1/analyze", json=payload)

        assert response.status_code == 422  # Validation error

    def test_analyze_response_includes_vulnerabilities(
        self, client: TestClient, sample_python_code: str
    ):
        """Test analyze response includes vulnerabilities"""
        payload = {
            "code_content": sample_python_code,
            "language": "python",
        }

        response = client.post("/api/v1/analyze", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert "vulnerabilities" in data
        assert isinstance(data["vulnerabilities"], list)


class TestResultsEndpoint:
    """Test cases for /results endpoint"""

    def test_get_results_not_found(self, client: TestClient):
        """Test getting results for non-existent analysis"""
        response = client.get("/api/v1/results/nonexistent-id")
        assert response.status_code == 404

    def test_get_results_after_analysis(
        self, client: TestClient, sample_python_code: str
    ):
        """Test getting results after analysis"""
        # First, run analysis
        analyze_payload = {
            "code_content": sample_python_code,
            "language": "python",
        }
        analyze_response = client.post("/api/v1/analyze", json=analyze_payload)
        analysis_id = analyze_response.json()["id"]

        # Then, get results
        results_response = client.get(f"/api/v1/results/{analysis_id}")

        assert results_response.status_code == 200
        data = results_response.json()
        assert data["id"] == analysis_id
        assert "vulnerabilities" in data

    def test_get_summary(self, client: TestClient, sample_python_code: str):
        """Test getting vulnerability summary"""
        # Run analysis
        analyze_payload = {
            "code_content": sample_python_code,
            "language": "python",
        }
        analyze_response = client.post("/api/v1/analyze", json=analyze_payload)
        analysis_id = analyze_response.json()["id"]

        # Get summary
        summary_response = client.get(f"/api/v1/results/{analysis_id}/summary")

        assert summary_response.status_code == 200
        data = summary_response.json()
        assert "total" in data
        assert "critical" in data
        assert "high" in data
        assert "medium" in data
        assert "low" in data
        assert "by_type" in data


class TestHealthEndpoint:
    """Test cases for health endpoint"""

    def test_health_check(self, client: TestClient):
        """Test health check endpoint"""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
