"""Unit tests for Pydantic schemas."""

from datetime import datetime

import pytest
from pydantic import ValidationError

from schemas.measurement_result import MeasurementResult
from schemas.dicom_metadata import DICOMMetadata, PixelSpacingInfo
from schemas.pipeline_states import ValidatedDICOM, SegmentationResult, LandmarkResult


class TestMeasurementResult:
    """Tests for MeasurementResult schema."""

    def test_valid_measurement_result(self):
        """Test creating a valid MeasurementResult."""
        result = MeasurementResult(
            dice_score=0.85,
            confidence=0.92,
            physical_measurements={
                "acetabular_angle_degrees": 35.5,
                "transischial_angle_degrees": -2.3,
                "ischial_distance_mm": 120.5,
            },
            landmarks=[
                {"x": 100.0, "y": 160.0, "confidence": 0.95, "label": "left_femoral_head"},
                {"x": 220.0, "y": 160.0, "confidence": 0.93, "label": "right_femoral_head"},
            ],
            timestamp=datetime.utcnow().isoformat(),
            dicom_metadata={
                "patient_id": "ANON",
                "modality": "DX",
                "study_date": "20240101",
            },
            processing_info={
                "pixel_spacing": [0.5, 0.5],
                "mock_mode": True,
                "processing_time_ms": 150.5,
            },
        )
        
        assert result.dice_score == 0.85
        assert result.confidence == 0.92
        assert len(result.landmarks) == 2

    def test_dice_score_range(self):
        """Test dice_score must be between 0 and 1."""
        with pytest.raises(ValidationError):
            MeasurementResult(
                dice_score=1.5,  # Invalid: > 1
                confidence=0.92,
                physical_measurements={"distance_mm": 100.0},
                landmarks=[],
                timestamp=datetime.utcnow().isoformat(),
                dicom_metadata={},
                processing_info={},
            )

    def test_confidence_range(self):
        """Test confidence must be between 0 and 1."""
        with pytest.raises(ValidationError):
            MeasurementResult(
                dice_score=0.85,
                confidence=-0.1,  # Invalid: < 0
                physical_measurements={"distance_mm": 100.0},
                landmarks=[],
                timestamp=datetime.utcnow().isoformat(),
                dicom_metadata={},
                processing_info={},
            )

    def test_negative_angle_allowed(self):
        """Test that negative angles are allowed."""
        result = MeasurementResult(
            dice_score=0.85,
            confidence=0.92,
            physical_measurements={
                "transischial_angle_degrees": -15.5,  # Negative angle
                "acetabular_angle_degrees": -5.0,
            },
            landmarks=[],
            timestamp=datetime.utcnow().isoformat(),
            dicom_metadata={},
            processing_info={},
        )
        
        assert result.physical_measurements["transischial_angle_degrees"] == -15.5

    def test_negative_distance_rejected(self):
        """Test that negative distances are rejected."""
        with pytest.raises(ValidationError):
            MeasurementResult(
                dice_score=0.85,
                confidence=0.92,
                physical_measurements={
                    "distance_mm": -50.0,  # Invalid: negative distance
                },
                landmarks=[],
                timestamp=datetime.utcnow().isoformat(),
                dicom_metadata={},
                processing_info={},
            )

    def test_json_serialization(self):
        """Test JSON serialization."""
        result = MeasurementResult(
            dice_score=0.85,
            confidence=0.92,
            physical_measurements={"distance_mm": 100.0},
            landmarks=[{"x": 100.0, "y": 160.0, "confidence": 0.95}],
            timestamp=datetime.utcnow().isoformat(),
            dicom_metadata={"modality": "DX"},
            processing_info={"mock_mode": True},
        )
        
        json_str = result.model_dump_json()
        assert "dice_score" in json_str
        assert "0.85" in json_str


class TestDICOMMetadata:
    """Tests for DICOMMetadata schema."""

    def test_valid_metadata(self):
        """Test creating valid DICOM metadata."""
        metadata = DICOMMetadata(
            patient_id="PATIENT001",
            study_instance_uid="1.2.3.4.5",
            series_instance_uid="1.2.3.4.5.6",
            sop_instance_uid="1.2.3.4.5.6.7",
            modality="DX",
            study_date="20240101",
            rows=320,
            columns=320,
            pixel_spacing=PixelSpacingInfo(row_spacing=0.5, col_spacing=0.5),
        )
        
        assert metadata.patient_id == "PATIENT001"
        assert metadata.modality == "DX"
        assert metadata.pixel_spacing.row_spacing == 0.5

    def test_optional_fields(self):
        """Test optional fields in DICOM metadata."""
        metadata = DICOMMetadata(
            patient_id="PATIENT001",
            study_instance_uid="1.2.3.4.5",
            series_instance_uid="1.2.3.4.5.6",
            sop_instance_uid="1.2.3.4.5.6.7",
            modality="DX",
        )
        
        assert metadata.study_date is None
        assert metadata.rows is None


class TestPixelSpacingInfo:
    """Tests for PixelSpacingInfo schema."""

    def test_valid_spacing(self):
        """Test valid pixel spacing."""
        spacing = PixelSpacingInfo(row_spacing=0.5, col_spacing=0.5)
        assert spacing.row_spacing == 0.5
        assert spacing.col_spacing == 0.5

    def test_non_square_spacing(self):
        """Test non-square pixel spacing."""
        spacing = PixelSpacingInfo(row_spacing=0.5, col_spacing=0.75)
        assert spacing.row_spacing != spacing.col_spacing

    def test_positive_spacing_required(self):
        """Test that positive spacing is required."""
        with pytest.raises(ValidationError):
            PixelSpacingInfo(row_spacing=-0.5, col_spacing=0.5)


class TestPipelineStates:
    """Tests for pipeline state schemas."""

    def test_validated_dicom(self):
        """Test ValidatedDICOM schema."""
        validated = ValidatedDICOM(
            file_path="/path/to/file.dcm",
            pixel_spacing=(0.5, 0.5),
            rows=320,
            columns=320,
            is_valid=True,
        )
        
        assert validated.is_valid
        assert validated.pixel_spacing == (0.5, 0.5)

    def test_segmentation_result(self):
        """Test SegmentationResult schema."""
        import numpy as np
        
        mask = np.zeros((320, 320), dtype=np.uint8)
        
        result = SegmentationResult(
            mask=mask.tolist(),  # Convert to list for serialization
            confidence=0.92,
            model_version="v1.0.0",
        )
        
        assert result.confidence == 0.92
        assert result.model_version == "v1.0.0"

    def test_landmark_result(self):
        """Test LandmarkResult schema."""
        result = LandmarkResult(
            landmarks=[
                {"x": 100.0, "y": 160.0, "confidence": 0.95, "label": "point1"},
                {"x": 220.0, "y": 160.0, "confidence": 0.93, "label": "point2"},
            ],
            confidence=0.94,
            model_version="v1.0.0",
        )
        
        assert len(result.landmarks) == 2
        assert result.confidence == 0.94


class TestSchemaIntegration:
    """Integration tests for schema validation in pipeline flow."""

    def test_full_pipeline_result(self):
        """Test a complete pipeline result structure."""
        result = MeasurementResult(
            dice_score=0.88,
            confidence=0.91,
            physical_measurements={
                "acetabular_angle_degrees": 42.5,
                "transischial_angle_degrees": 1.2,
                "ischial_distance_mm": 115.3,
                "femoral_head_diameter_left_mm": 48.5,
                "femoral_head_diameter_right_mm": 47.8,
            },
            landmarks=[
                {"x": 100.0, "y": 160.0, "confidence": 0.95, "label": "left_femoral_head"},
                {"x": 220.0, "y": 160.0, "confidence": 0.93, "label": "right_femoral_head"},
                {"x": 160.0, "y": 100.0, "confidence": 0.88, "label": "acetabular_center"},
                {"x": 160.0, "y": 80.0, "confidence": 0.91, "label": "pubic_symphysis"},
                {"x": 100.0, "y": 200.0, "confidence": 0.87, "label": "left_ischial"},
                {"x": 220.0, "y": 200.0, "confidence": 0.89, "label": "right_ischial"},
            ],
            timestamp="2024-01-15T10:30:00Z",
            dicom_metadata={
                "patient_id": "ANON-001",
                "modality": "DX",
                "study_date": "20240115",
                "body_part": "PELVIS",
            },
            processing_info={
                "pixel_spacing": [0.5, 0.5],
                "mock_mode": False,
                "processing_time_ms": 245.7,
                "model_version": "v2.1.0",
            },
        )
        
        # Validate structure
        assert len(result.physical_measurements) == 5
        assert len(result.landmarks) == 6
        
        # Validate JSON export (for GSPS compatibility)
        json_data = result.model_dump()
        assert "physical_measurements" in json_data
        assert "landmarks" in json_data

