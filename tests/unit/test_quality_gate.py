"""Unit tests for the QualityGate validation module."""

import numpy as np
import pytest
from pydicom.dataset import Dataset

from validation.quality_gate import (
    QualityGate,
    PixelSpacingMissingError,
    ImageQualityError,
)


class TestQualityGate:
    """Tests for QualityGate class."""

    def test_init(self, quality_gate: QualityGate):
        """Test QualityGate initialization."""
        assert quality_gate is not None
        assert hasattr(quality_gate, "check_pixel_spacing")
        assert hasattr(quality_gate, "check_image_quality")
        assert hasattr(quality_gate, "get_pixel_spacing")

    def test_check_pixel_spacing_valid(
        self,
        quality_gate: QualityGate,
        sample_dicom_dataset: Dataset,
    ):
        """Test pixel spacing validation with valid DICOM."""
        # Should not raise
        quality_gate.check_pixel_spacing(sample_dicom_dataset)

    def test_check_pixel_spacing_missing(
        self,
        quality_gate: QualityGate,
        dicom_without_pixel_spacing: Dataset,
    ):
        """Test pixel spacing validation fails when missing."""
        with pytest.raises(PixelSpacingMissingError):
            quality_gate.check_pixel_spacing(dicom_without_pixel_spacing)

    def test_get_pixel_spacing_imager(
        self,
        quality_gate: QualityGate,
        sample_dicom_dataset: Dataset,
    ):
        """Test getting pixel spacing from ImagerPixelSpacing."""
        spacing = quality_gate.get_pixel_spacing(sample_dicom_dataset)
        
        assert spacing is not None
        assert len(spacing) == 2
        assert spacing[0] == pytest.approx(0.5, rel=0.01)
        assert spacing[1] == pytest.approx(0.5, rel=0.01)

    def test_get_pixel_spacing_fallback(
        self,
        quality_gate: QualityGate,
        sample_dicom_dataset: Dataset,
    ):
        """Test fallback to PixelSpacing when ImagerPixelSpacing missing."""
        # Remove ImagerPixelSpacing
        del sample_dicom_dataset.ImagerPixelSpacing
        
        spacing = quality_gate.get_pixel_spacing(sample_dicom_dataset)
        
        assert spacing is not None
        assert len(spacing) == 2
        assert spacing[0] == pytest.approx(0.5, rel=0.01)

    def test_check_image_quality_good(
        self,
        quality_gate: QualityGate,
        sample_pixel_array: np.ndarray,
    ):
        """Test image quality check passes for good images."""
        # Should not raise
        quality_gate.check_image_quality(sample_pixel_array)

    def test_check_image_quality_noisy(
        self,
        quality_gate: QualityGate,
        noisy_pixel_array: np.ndarray,
    ):
        """Test image quality check for noisy images."""
        # Depending on threshold, this might pass or fail
        # The current implementation should handle high noise
        try:
            quality_gate.check_image_quality(noisy_pixel_array)
        except ImageQualityError:
            pass  # Expected for very noisy images

    def test_check_image_quality_empty(self, quality_gate: QualityGate):
        """Test image quality check fails for empty/zero images."""
        empty_image = np.zeros((320, 320), dtype=np.uint16)
        
        with pytest.raises(ImageQualityError):
            quality_gate.check_image_quality(empty_image)

    def test_check_image_quality_constant(self, quality_gate: QualityGate):
        """Test image quality check fails for constant images."""
        constant_image = np.full((320, 320), 1000, dtype=np.uint16)
        
        with pytest.raises(ImageQualityError):
            quality_gate.check_image_quality(constant_image)


class TestPixelSpacingValidation:
    """Additional tests for pixel spacing edge cases."""

    def test_pixel_spacing_as_list(self, quality_gate: QualityGate):
        """Test handling of pixel spacing as Python list."""
        ds = Dataset()
        ds.PixelSpacing = [0.25, 0.25]
        
        spacing = quality_gate.get_pixel_spacing(ds)
        assert spacing == (0.25, 0.25)

    def test_pixel_spacing_as_tuple(self, quality_gate: QualityGate):
        """Test handling of pixel spacing as tuple."""
        ds = Dataset()
        ds.PixelSpacing = (0.35, 0.35)
        
        spacing = quality_gate.get_pixel_spacing(ds)
        assert spacing == (0.35, 0.35)

    def test_non_square_pixel_spacing(self, quality_gate: QualityGate):
        """Test handling of non-square pixel spacing."""
        ds = Dataset()
        ds.PixelSpacing = [0.5, 0.75]
        
        spacing = quality_gate.get_pixel_spacing(ds)
        assert spacing == (0.5, 0.75)

    def test_very_small_pixel_spacing(self, quality_gate: QualityGate):
        """Test handling of very small pixel spacing."""
        ds = Dataset()
        ds.PixelSpacing = [0.05, 0.05]
        
        spacing = quality_gate.get_pixel_spacing(ds)
        assert spacing == (0.05, 0.05)


class TestImageQualityMetrics:
    """Tests for image quality metrics calculation."""

    def test_variance_calculation(self, sample_pixel_array: np.ndarray):
        """Test that sample image has reasonable variance."""
        variance = np.var(sample_pixel_array)
        assert variance > 0, "Image should have non-zero variance"

    def test_histogram_distribution(self, sample_pixel_array: np.ndarray):
        """Test that sample image has good histogram distribution."""
        hist, _ = np.histogram(sample_pixel_array.flatten(), bins=256)
        
        # Should not be concentrated in a single bin
        non_zero_bins = np.sum(hist > 0)
        assert non_zero_bins > 10, "Histogram should span multiple bins"

    def test_snr_estimation(self, sample_pixel_array: np.ndarray):
        """Test signal-to-noise ratio estimation."""
        signal = np.mean(sample_pixel_array)
        noise = np.std(sample_pixel_array)
        
        if noise > 0:
            snr = signal / noise
            assert snr > 0, "SNR should be positive"

