"""Pytest configuration and shared fixtures for DICOM Pipeline tests."""

import os
import sys
from pathlib import Path
from typing import Generator, Tuple
from unittest.mock import MagicMock

import numpy as np
import pytest

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import after path setup
import pydicom
from pydicom.dataset import Dataset, FileDataset
from pydicom.uid import ExplicitVRLittleEndian

from models.segmentation import SegmentationModel
from models.landmark_detection import LandmarkDetectionModel
from validation.quality_gate import QualityGate
from geometry.angle_calculator import GeometryEngine
from mlops.evaluation import EvaluationEngine


# ============================================================================
# DICOM Fixtures
# ============================================================================

@pytest.fixture
def sample_pixel_array() -> np.ndarray:
    """Generate a sample 320x320 grayscale image array."""
    # Create a realistic medical image pattern
    image = np.zeros((320, 320), dtype=np.uint16)
    
    # Add some structure (simulated hip anatomy)
    y, x = np.ogrid[:320, :320]
    
    # Left femoral head
    left_head = ((x - 100) ** 2 + (y - 160) ** 2) < 40 ** 2
    image[left_head] = 2000
    
    # Right femoral head
    right_head = ((x - 220) ** 2 + (y - 160) ** 2) < 40 ** 2
    image[right_head] = 2000
    
    # Pelvis structure
    pelvis = ((y - 100) < 60) & ((y - 100) > 20) & (x > 80) & (x < 240)
    image[pelvis] = 1500
    
    # Add some noise
    noise = np.random.normal(0, 100, image.shape).astype(np.int16)
    image = np.clip(image.astype(np.int32) + noise, 0, 4095).astype(np.uint16)
    
    return image


@pytest.fixture
def sample_dicom_dataset(sample_pixel_array: np.ndarray) -> Dataset:
    """Create a sample DICOM dataset for testing."""
    # Create file meta
    file_meta = pydicom.Dataset()
    file_meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.2"
    file_meta.MediaStorageSOPInstanceUID = "1.2.3.4.5.6.7.8.9"
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    
    # Create dataset
    ds = FileDataset(
        filename_or_obj="test.dcm",
        dataset={},
        file_meta=file_meta,
        preamble=b"\x00" * 128,
    )
    
    # Patient info (for PII scrubbing tests)
    ds.PatientName = "Test^Patient"
    ds.PatientID = "TEST123"
    ds.PatientBirthDate = "19800101"
    ds.PatientSex = "M"
    ds.PatientAge = "044Y"
    
    # Study info
    ds.StudyInstanceUID = "1.2.3.4.5.6.7.8.9.10"
    ds.SeriesInstanceUID = "1.2.3.4.5.6.7.8.9.10.11"
    ds.SOPInstanceUID = "1.2.3.4.5.6.7.8.9"
    ds.SOPClassUID = "1.2.840.10008.5.1.4.1.1.2"
    ds.Modality = "MR"
    ds.StudyDate = "20240101"
    ds.StudyTime = "120000"
    
    # Image info
    ds.Rows = 320
    ds.Columns = 320
    ds.BitsAllocated = 16
    ds.BitsStored = 12
    ds.HighBit = 11
    ds.PixelRepresentation = 0
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    
    # Pixel spacing (critical for geometry calculations)
    ds.ImagerPixelSpacing = [0.5, 0.5]
    ds.PixelSpacing = [0.5, 0.5]
    
    # Pixel data
    ds.PixelData = sample_pixel_array.tobytes()
    
    return ds


@pytest.fixture
def sample_dicom_file(
    sample_dicom_dataset: Dataset,
    tmp_path: Path,
) -> Path:
    """Create a temporary DICOM file for testing."""
    dicom_path = tmp_path / "test_sample.dcm"
    sample_dicom_dataset.save_as(str(dicom_path))
    return dicom_path


@pytest.fixture
def dicom_without_pixel_spacing(sample_dicom_dataset: Dataset) -> Dataset:
    """Create a DICOM dataset without pixel spacing (for validation tests)."""
    ds = sample_dicom_dataset.copy()
    if hasattr(ds, "ImagerPixelSpacing"):
        del ds.ImagerPixelSpacing
    if hasattr(ds, "PixelSpacing"):
        del ds.PixelSpacing
    return ds


@pytest.fixture
def noisy_pixel_array() -> np.ndarray:
    """Generate a very noisy image for quality gate tests."""
    noise = np.random.randint(0, 4095, (320, 320), dtype=np.uint16)
    return noise


# ============================================================================
# Model Fixtures
# ============================================================================

@pytest.fixture
def mock_segmentation_model() -> SegmentationModel:
    """Create a mock segmentation model for testing."""
    return SegmentationModel(mock_mode=True)


@pytest.fixture
def mock_landmark_model() -> LandmarkDetectionModel:
    """Create a mock landmark detection model for testing."""
    return LandmarkDetectionModel(mock_mode=True)


@pytest.fixture
def sample_segmentation_mask() -> np.ndarray:
    """Generate a sample segmentation mask."""
    mask = np.zeros((320, 320), dtype=np.uint8)
    
    # Simulate hip segmentation regions
    y, x = np.ogrid[:320, :320]
    
    # Left femoral head region
    left_region = ((x - 100) ** 2 + (y - 160) ** 2) < 35 ** 2
    mask[left_region] = 1
    
    # Right femoral head region
    right_region = ((x - 220) ** 2 + (y - 160) ** 2) < 35 ** 2
    mask[right_region] = 1
    
    return mask


@pytest.fixture
def sample_landmarks() -> list:
    """Generate sample landmark coordinates."""
    return [
        (100.0, 160.0, 0.95),   # Left femoral head center
        (220.0, 160.0, 0.93),   # Right femoral head center
        (160.0, 100.0, 0.88),   # Acetabular center
        (160.0, 80.0, 0.91),    # Pubic symphysis
        (100.0, 200.0, 0.87),   # Left ischial tuberosity
        (220.0, 200.0, 0.89),   # Right ischial tuberosity
    ]


# ============================================================================
# Geometry Fixtures
# ============================================================================

@pytest.fixture
def geometry_engine() -> GeometryEngine:
    """Create a geometry engine with default pixel spacing."""
    return GeometryEngine(pixel_spacing=(0.5, 0.5))


@pytest.fixture
def quality_gate() -> QualityGate:
    """Create a quality gate instance."""
    return QualityGate()


# ============================================================================
# MLOps Fixtures
# ============================================================================

@pytest.fixture
def evaluation_engine() -> EvaluationEngine:
    """Create an evaluation engine instance."""
    return EvaluationEngine()


@pytest.fixture
def sample_evaluation_dataset(
    sample_pixel_array: np.ndarray,
    sample_segmentation_mask: np.ndarray,
) -> list:
    """Create a sample dataset for model evaluation."""
    # Create 5 sample image/mask pairs
    dataset = []
    for i in range(5):
        # Add slight variations
        image = sample_pixel_array + np.random.randint(-50, 50, sample_pixel_array.shape)
        image = np.clip(image, 0, 4095).astype(np.uint16)
        
        # Ground truth is the same mask
        dataset.append((image, sample_segmentation_mask))
    
    return dataset


# ============================================================================
# API Fixtures
# ============================================================================

@pytest.fixture
def test_client():
    """Create a FastAPI test client."""
    from fastapi.testclient import TestClient
    from api.main import app
    
    return TestClient(app)


@pytest.fixture
def api_base_url() -> str:
    """Base URL for API tests."""
    return "/api/v1"


# ============================================================================
# Utility Functions
# ============================================================================

def assert_valid_measurement_result(result: dict) -> None:
    """Assert that a measurement result has all required fields."""
    required_fields = [
        "dice_score",
        "confidence",
        "physical_measurements",
        "landmarks",
        "timestamp",
        "dicom_metadata",
        "processing_info",
    ]
    
    for field in required_fields:
        assert field in result, f"Missing required field: {field}"
    
    # Validate types
    assert isinstance(result["dice_score"], (int, float))
    assert isinstance(result["confidence"], (int, float))
    assert isinstance(result["physical_measurements"], dict)
    assert isinstance(result["landmarks"], list)
    assert isinstance(result["timestamp"], str)
    assert isinstance(result["dicom_metadata"], dict)
    assert isinstance(result["processing_info"], dict)


def assert_valid_landmarks(landmarks: list, min_count: int = 4) -> None:
    """Assert that landmarks are valid."""
    assert len(landmarks) >= min_count, f"Expected at least {min_count} landmarks"
    
    for i, landmark in enumerate(landmarks):
        assert len(landmark) >= 3, f"Landmark {i} should have (x, y, confidence)"
        x, y, conf = landmark[0], landmark[1], landmark[2]
        assert isinstance(x, (int, float)), f"Landmark {i} x should be numeric"
        assert isinstance(y, (int, float)), f"Landmark {i} y should be numeric"
        assert 0 <= conf <= 1, f"Landmark {i} confidence should be 0-1"

