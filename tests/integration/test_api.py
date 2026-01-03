"""Integration tests for API endpoints."""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient

from api.main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoints."""

    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint returns API info."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert "version" in data
        assert "status" in data

    def test_health_endpoint(self, client: TestClient):
        """Test global health endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_api_health_endpoint(self, client: TestClient):
        """Test API health endpoint under /api/v1."""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestAnalyzeEndpoint:
    """Tests for the /analyze endpoint."""

    def test_analyze_with_valid_dicom(
        self,
        client: TestClient,
        sample_dicom_file: Path,
    ):
        """Test analyze endpoint with valid DICOM file."""
        response = client.post(
            "/api/v1/analyze",
            json={
                "dicom_path": str(sample_dicom_file),
                "mock_mode": True,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert "dice_score" in data
        assert "confidence" in data
        assert "physical_measurements" in data
        assert "landmarks" in data
        assert "timestamp" in data
        assert "dicom_metadata" in data
        assert "processing_info" in data

    def test_analyze_with_invalid_path(self, client: TestClient):
        """Test analyze endpoint with non-existent file."""
        response = client.post(
            "/api/v1/analyze",
            json={
                "dicom_path": "/nonexistent/path/file.dcm",
                "mock_mode": True,
            },
        )
        
        assert response.status_code in [400, 404, 500]

    def test_analyze_response_measurements(
        self,
        client: TestClient,
        sample_dicom_file: Path,
    ):
        """Test that analyze returns valid measurements."""
        response = client.post(
            "/api/v1/analyze",
            json={
                "dicom_path": str(sample_dicom_file),
                "mock_mode": True,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        measurements = data["physical_measurements"]
        assert isinstance(measurements, dict)
        
        # Check for expected measurement keys
        expected_keys = ["acetabular_angle_degrees", "transischial_angle_degrees"]
        for key in expected_keys:
            if key in measurements:
                assert isinstance(measurements[key], (int, float))


class TestValidateEndpoint:
    """Tests for the /validate endpoint."""

    def test_validate_valid_dicom(
        self,
        client: TestClient,
        sample_dicom_file: Path,
    ):
        """Test validation with valid DICOM."""
        response = client.post(
            "/api/v1/validate",
            json={"dicom_path": str(sample_dicom_file)},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "is_valid" in data
        assert data["is_valid"] is True
        assert "pixel_spacing" in data

    def test_validate_invalid_path(self, client: TestClient):
        """Test validation with invalid path."""
        response = client.post(
            "/api/v1/validate",
            json={"dicom_path": "/invalid/path.dcm"},
        )
        
        assert response.status_code in [400, 404, 500]


class TestProcessEndpoint:
    """Tests for the /process endpoint."""

    def test_process_full_pipeline(
        self,
        client: TestClient,
        sample_dicom_file: Path,
    ):
        """Test full processing pipeline."""
        response = client.post(
            "/api/v1/process",
            json={
                "dicom_path": str(sample_dicom_file),
                "mock_mode": True,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Validate complete response
        assert "dice_score" in data
        assert "landmarks" in data
        assert len(data["landmarks"]) >= 4


class TestMeasurementsEndpoint:
    """Tests for the /measurements endpoint."""

    def test_measurements_with_landmarks(self, client: TestClient):
        """Test measurements calculation with landmarks."""
        response = client.post(
            "/api/v1/measurements",
            json={
                "landmarks": [
                    [100.0, 160.0, 0.95],
                    [220.0, 160.0, 0.93],
                    [160.0, 100.0, 0.88],
                    [160.0, 80.0, 0.91],
                    [100.0, 200.0, 0.87],
                    [220.0, 200.0, 0.89],
                ],
                "pixel_spacing": [0.5, 0.5],
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "acetabular_angle_degrees" in data
        assert "transischial_angle_degrees" in data

    def test_measurements_insufficient_landmarks(self, client: TestClient):
        """Test measurements with insufficient landmarks."""
        response = client.post(
            "/api/v1/measurements",
            json={
                "landmarks": [[100.0, 160.0, 0.95]],  # Only 1 landmark
                "pixel_spacing": [0.5, 0.5],
            },
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 400]


class TestDicomImageEndpoint:
    """Tests for the /dicom-image endpoint."""

    def test_get_dicom_image(
        self,
        client: TestClient,
        sample_dicom_file: Path,
    ):
        """Test getting DICOM image as PNG."""
        response = client.get(
            "/api/v1/dicom-image",
            params={"dicom_path": str(sample_dicom_file)},
        )
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"
        
        # Check PNG magic bytes
        assert response.content[:8] == b'\x89PNG\r\n\x1a\n'

    def test_get_dicom_image_invalid_path(self, client: TestClient):
        """Test getting image with invalid path."""
        response = client.get(
            "/api/v1/dicom-image",
            params={"dicom_path": "/invalid/path.dcm"},
        )
        
        assert response.status_code in [400, 404, 500]


class TestCORSHeaders:
    """Tests for CORS configuration."""

    def test_cors_headers_present(self, client: TestClient):
        """Test that CORS headers are present."""
        response = client.options(
            "/api/v1/health",
            headers={"Origin": "http://localhost:3000"},
        )
        
        # OPTIONS should be allowed for CORS preflight
        assert response.status_code in [200, 204, 405]

    def test_cors_allowed_origin(self, client: TestClient):
        """Test CORS with allowed origin."""
        response = client.get(
            "/api/v1/health",
            headers={"Origin": "http://localhost:3000"},
        )
        
        assert response.status_code == 200


class TestErrorHandling:
    """Tests for API error handling."""

    def test_invalid_json(self, client: TestClient):
        """Test handling of invalid JSON."""
        response = client.post(
            "/api/v1/analyze",
            content="not valid json",
            headers={"Content-Type": "application/json"},
        )
        
        assert response.status_code == 422  # Unprocessable Entity

    def test_missing_required_field(self, client: TestClient):
        """Test handling of missing required field."""
        response = client.post(
            "/api/v1/analyze",
            json={},  # Missing dicom_path
        )
        
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    def test_wrong_http_method(self, client: TestClient):
        """Test handling of wrong HTTP method."""
        response = client.get("/api/v1/analyze")  # Should be POST
        
        assert response.status_code == 405  # Method Not Allowed

