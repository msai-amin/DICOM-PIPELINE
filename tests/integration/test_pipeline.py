"""Integration tests for the complete pipeline."""

import numpy as np
import pytest
from pathlib import Path
from pydicom.dataset import Dataset

from ingestion.dicom_loader import load_dicom, extract_pixel_array, get_metadata
from ingestion.pii_scrubber import scrub_pii
from validation.quality_gate import QualityGate
from models.segmentation import SegmentationModel
from models.landmark_detection import LandmarkDetectionModel
from geometry.angle_calculator import GeometryEngine
from schemas.measurement_result import MeasurementResult


class TestDICOMIngestion:
    """Tests for DICOM ingestion pipeline."""

    def test_load_dicom_file(self, sample_dicom_file: Path):
        """Test loading a DICOM file."""
        ds = load_dicom(str(sample_dicom_file))
        
        assert ds is not None
        assert hasattr(ds, "PixelData")
        assert hasattr(ds, "Rows")
        assert hasattr(ds, "Columns")

    def test_extract_pixel_array(self, sample_dicom_file: Path):
        """Test extracting pixel array from DICOM."""
        ds = load_dicom(str(sample_dicom_file))
        pixel_array = extract_pixel_array(ds)
        
        assert isinstance(pixel_array, np.ndarray)
        assert pixel_array.shape == (ds.Rows, ds.Columns)

    def test_get_metadata(self, sample_dicom_file: Path):
        """Test extracting metadata from DICOM."""
        ds = load_dicom(str(sample_dicom_file))
        metadata = get_metadata(ds)
        
        assert isinstance(metadata, dict)
        assert "Modality" in metadata
        assert "Rows" in metadata
        assert "Columns" in metadata


class TestValidationPipeline:
    """Tests for validation pipeline."""

    def test_quality_gate_validation(
        self,
        sample_dicom_file: Path,
        quality_gate: QualityGate,
    ):
        """Test full quality gate validation."""
        ds = load_dicom(str(sample_dicom_file))
        
        # Should not raise
        quality_gate.check_pixel_spacing(ds)
        
        pixel_array = extract_pixel_array(ds)
        quality_gate.check_image_quality(pixel_array)

    def test_pii_scrubbing(self, sample_dicom_file: Path):
        """Test PII scrubbing in pipeline."""
        ds = load_dicom(str(sample_dicom_file))
        original_name = str(ds.PatientName)
        
        scrubbed = scrub_pii(ds)
        
        assert str(scrubbed.PatientName) != original_name
        # Pixel data should be preserved
        assert scrubbed.PixelData == ds.PixelData


class TestInferencePipeline:
    """Tests for model inference pipeline."""

    def test_segmentation_inference(
        self,
        sample_pixel_array: np.ndarray,
        mock_segmentation_model: SegmentationModel,
    ):
        """Test segmentation model inference."""
        mask, confidence = mock_segmentation_model.predict(sample_pixel_array)
        
        assert isinstance(mask, np.ndarray)
        assert mask.shape == sample_pixel_array.shape
        assert 0 <= confidence <= 1

    def test_landmark_detection(
        self,
        sample_pixel_array: np.ndarray,
        mock_landmark_model: LandmarkDetectionModel,
    ):
        """Test landmark detection inference."""
        landmarks, confidence = mock_landmark_model.predict(sample_pixel_array)
        
        assert isinstance(landmarks, list)
        assert len(landmarks) >= 4  # Should detect at least 4 landmarks
        assert 0 <= confidence <= 1
        
        # Validate landmark structure
        for landmark in landmarks:
            assert len(landmark) >= 3  # (x, y, confidence)


class TestGeometryPipeline:
    """Tests for geometry calculation pipeline."""

    def test_pixel_to_mm_conversion(
        self,
        geometry_engine: GeometryEngine,
    ):
        """Test pixel to mm conversion in pipeline."""
        distance = geometry_engine.calculate_distance_mm(
            (0, 0),
            (100, 0),
        )
        
        # 100 pixels * 0.5mm = 50mm
        assert distance == pytest.approx(50.0, rel=0.01)

    def test_angle_calculations(
        self,
        geometry_engine: GeometryEngine,
        sample_landmarks: list,
    ):
        """Test angle calculations in pipeline."""
        transischial = geometry_engine.calculate_transischial_angle(sample_landmarks)
        acetabular = geometry_engine.calculate_acetabular_angle(sample_landmarks)
        
        assert isinstance(transischial, float)
        assert isinstance(acetabular, float)


class TestEndToEndPipeline:
    """End-to-end pipeline tests."""

    def test_full_pipeline(
        self,
        sample_dicom_file: Path,
        quality_gate: QualityGate,
        mock_segmentation_model: SegmentationModel,
        mock_landmark_model: LandmarkDetectionModel,
    ):
        """Test complete pipeline from DICOM to measurements."""
        # Step 1: Load DICOM
        ds = load_dicom(str(sample_dicom_file))
        assert ds is not None
        
        # Step 2: Validate
        quality_gate.check_pixel_spacing(ds)
        pixel_spacing = quality_gate.get_pixel_spacing(ds)
        
        # Step 3: Extract pixel array
        pixel_array = extract_pixel_array(ds)
        quality_gate.check_image_quality(pixel_array)
        
        # Step 4: Scrub PII
        scrubbed_ds = scrub_pii(ds)
        
        # Step 5: Run segmentation
        seg_mask, seg_confidence = mock_segmentation_model.predict(pixel_array)
        assert seg_mask is not None
        
        # Step 6: Detect landmarks
        landmarks, landmark_confidence = mock_landmark_model.predict(pixel_array)
        assert len(landmarks) >= 4
        
        # Step 7: Calculate geometry
        geometry_engine = GeometryEngine(pixel_spacing=pixel_spacing)
        
        transischial_angle = geometry_engine.calculate_transischial_angle(landmarks)
        acetabular_angle = geometry_engine.calculate_acetabular_angle(landmarks)
        
        # Step 8: Create result
        from datetime import datetime
        
        result = MeasurementResult(
            dice_score=0.85,  # Mock value
            confidence=min(seg_confidence, landmark_confidence),
            physical_measurements={
                "transischial_angle_degrees": transischial_angle,
                "acetabular_angle_degrees": acetabular_angle,
            },
            landmarks=[
                {"x": l[0], "y": l[1], "confidence": l[2]}
                for l in landmarks
            ],
            timestamp=datetime.utcnow().isoformat(),
            dicom_metadata={
                "modality": str(ds.Modality),
                "rows": ds.Rows,
                "columns": ds.Columns,
            },
            processing_info={
                "pixel_spacing": list(pixel_spacing),
                "mock_mode": True,
            },
        )
        
        # Validate result
        assert result.dice_score == 0.85
        assert len(result.landmarks) >= 4
        assert "transischial_angle_degrees" in result.physical_measurements

    def test_pipeline_with_mock_mode(
        self,
        sample_dicom_file: Path,
    ):
        """Test pipeline runs correctly in mock mode."""
        # This simulates the API behavior
        from main import run_pipeline
        
        result = run_pipeline(str(sample_dicom_file), mock_mode=True)
        
        assert result is not None
        assert "dice_score" in result
        assert "landmarks" in result
        assert "physical_measurements" in result


class TestPipelineErrorHandling:
    """Tests for pipeline error handling."""

    def test_invalid_dicom_path(self):
        """Test handling of invalid DICOM path."""
        with pytest.raises(FileNotFoundError):
            load_dicom("/nonexistent/file.dcm")

    def test_corrupted_dicom(self, tmp_path: Path):
        """Test handling of corrupted DICOM file."""
        # Create a corrupted file
        corrupted_file = tmp_path / "corrupted.dcm"
        corrupted_file.write_bytes(b"not a valid dicom file")
        
        with pytest.raises(Exception):  # Could be various pydicom exceptions
            load_dicom(str(corrupted_file))

    def test_missing_pixel_spacing(
        self,
        quality_gate: QualityGate,
        dicom_without_pixel_spacing: Dataset,
    ):
        """Test handling of missing pixel spacing."""
        from validation.quality_gate import PixelSpacingMissingError
        
        with pytest.raises(PixelSpacingMissingError):
            quality_gate.check_pixel_spacing(dicom_without_pixel_spacing)


class TestDataIntegrity:
    """Tests for data integrity through pipeline."""

    def test_pixel_data_unchanged(self, sample_dicom_file: Path):
        """Test that pixel data is not modified through pipeline."""
        ds = load_dicom(str(sample_dicom_file))
        original_pixel_data = ds.PixelData
        
        # Run through pipeline steps
        scrubbed = scrub_pii(ds)
        pixel_array = extract_pixel_array(scrubbed)
        
        # Verify pixel data integrity
        assert scrubbed.PixelData == original_pixel_data

    def test_metadata_preserved(self, sample_dicom_file: Path):
        """Test that critical metadata is preserved."""
        ds = load_dicom(str(sample_dicom_file))
        
        original_rows = ds.Rows
        original_columns = ds.Columns
        original_spacing = list(ds.PixelSpacing)
        
        scrubbed = scrub_pii(ds)
        
        assert scrubbed.Rows == original_rows
        assert scrubbed.Columns == original_columns
        assert list(scrubbed.PixelSpacing) == original_spacing

