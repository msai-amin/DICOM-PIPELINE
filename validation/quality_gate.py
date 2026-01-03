"""Quality gate for DICOM validation."""

import logging
from typing import Optional, Tuple

import numpy as np
import pydicom
from pydicom.dataset import Dataset

from .histogram_analyzer import detect_noise

logger = logging.getLogger(__name__)


class MissingPixelSpacingError(Exception):
    """Raised when pixel spacing metadata is missing from DICOM file."""
    
    def __init__(self, message: str = "Pixel spacing metadata is missing"):
        self.message = message
        super().__init__(self.message)


class ImageQualityError(Exception):
    """Raised when image fails quality checks."""
    
    def __init__(self, message: str = "Image quality check failed"):
        self.message = message
        super().__init__(self.message)


class QualityGate:
    """Quality gate for validating DICOM files and image quality."""
    
    def __init__(self, noise_threshold: float = 0.1):
        """
        Initialize QualityGate.
        
        Args:
            noise_threshold: Threshold for noise detection (default: 0.1)
        """
        self.noise_threshold = noise_threshold
        logger.info(f"QualityGate initialized with noise_threshold={noise_threshold}")
    
    def check_pixel_spacing(self, ds: Dataset) -> bool:
        """
        Check if pixel spacing metadata exists in DICOM dataset.
        
        Checks for either 'ImagerPixelSpacing' or 'PixelSpacing' tags.
        
        Args:
            ds: pydicom Dataset to validate
            
        Returns:
            bool: True if pixel spacing exists, False otherwise
            
        Raises:
            MissingPixelSpacingError: If pixel spacing is missing
        """
        logger.debug("Checking for pixel spacing metadata")
        
        has_imager_pixel_spacing = hasattr(ds, 'ImagerPixelSpacing') and ds.ImagerPixelSpacing is not None
        has_pixel_spacing = hasattr(ds, 'PixelSpacing') and ds.PixelSpacing is not None
        
        if has_imager_pixel_spacing:
            spacing = ds.ImagerPixelSpacing
            logger.info(f"Found ImagerPixelSpacing: {spacing}")
            return True
        elif has_pixel_spacing:
            spacing = ds.PixelSpacing
            logger.info(f"Found PixelSpacing: {spacing}")
            return True
        else:
            logger.error("Pixel spacing metadata not found in DICOM dataset")
            raise MissingPixelSpacingError(
                "Neither 'ImagerPixelSpacing' nor 'PixelSpacing' found in DICOM metadata. "
                "Physical measurements cannot be calculated without pixel spacing information."
            )
    
    def get_pixel_spacing(self, ds: Dataset) -> Tuple[float, float]:
        """
        Get pixel spacing from DICOM dataset.
        
        Args:
            ds: pydicom Dataset
            
        Returns:
            Tuple[float, float]: Pixel spacing as (row_spacing, column_spacing) in mm
            
        Raises:
            MissingPixelSpacingError: If pixel spacing is missing
        """
        if hasattr(ds, 'ImagerPixelSpacing') and ds.ImagerPixelSpacing is not None:
            spacing = ds.ImagerPixelSpacing
            # Handle pydicom MultiValue, list, tuple, or other iterable
            try:
                spacing_list = list(spacing) if hasattr(spacing, '__iter__') else [spacing]
                if len(spacing_list) >= 2:
                    return (float(spacing_list[0]), float(spacing_list[1]))
                else:
                    logger.warning(f"Unexpected ImagerPixelSpacing format: {spacing}")
                    raise MissingPixelSpacingError(f"Invalid ImagerPixelSpacing format: {spacing}")
            except (ValueError, TypeError) as e:
                logger.warning(f"Error parsing ImagerPixelSpacing: {spacing}, error: {e}")
                raise MissingPixelSpacingError(f"Invalid ImagerPixelSpacing format: {spacing}")
        elif hasattr(ds, 'PixelSpacing') and ds.PixelSpacing is not None:
            spacing = ds.PixelSpacing
            # Handle pydicom MultiValue, list, tuple, or other iterable
            try:
                spacing_list = list(spacing) if hasattr(spacing, '__iter__') else [spacing]
                if len(spacing_list) >= 2:
                    return (float(spacing_list[0]), float(spacing_list[1]))
                else:
                    logger.warning(f"Unexpected PixelSpacing format: {spacing}")
                    raise MissingPixelSpacingError(f"Invalid PixelSpacing format: {spacing}")
            except (ValueError, TypeError) as e:
                logger.warning(f"Error parsing PixelSpacing: {spacing}, error: {e}")
                raise MissingPixelSpacingError(f"Invalid PixelSpacing format: {spacing}")
        else:
            raise MissingPixelSpacingError("Pixel spacing not found")
    
    def check_image_quality(self, pixel_array: np.ndarray) -> bool:
        """
        Check image quality using histogram-based noise detection.
        
        Args:
            pixel_array: Image pixel array as numpy array
            
        Returns:
            bool: True if image quality is acceptable, False otherwise
            
        Raises:
            ImageQualityError: If image quality check fails
        """
        logger.debug("Checking image quality")
        
        if pixel_array is None or pixel_array.size == 0:
            logger.error("Empty or invalid pixel array")
            raise ImageQualityError("Pixel array is empty or invalid")
        
        # Check for excessive noise
        is_noisy = detect_noise(pixel_array, threshold=self.noise_threshold)
        
        if is_noisy:
            logger.error(f"Image quality check failed: excessive noise detected (threshold={self.noise_threshold})")
            raise ImageQualityError(
                f"Image quality check failed: excessive noise detected. "
                f"Image may be corrupted or of insufficient quality for analysis."
            )
        
        # Check for reasonable image dimensions
        if pixel_array.shape[0] < 64 or pixel_array.shape[1] < 64:
            logger.warning(f"Image dimensions are very small: {pixel_array.shape}")
            # Don't fail, but log a warning
        
        logger.info("Image quality check passed")
        return True
    
    def validate(self, ds: Dataset, pixel_array: np.ndarray) -> bool:
        """
        Run all quality gate checks.
        
        Args:
            ds: pydicom Dataset
            pixel_array: Image pixel array
            
        Returns:
            bool: True if all checks pass
            
        Raises:
            MissingPixelSpacingError: If pixel spacing check fails
            ImageQualityError: If image quality check fails
        """
        logger.info("Running quality gate validation")
        
        # Check pixel spacing
        self.check_pixel_spacing(ds)
        
        # Check image quality
        self.check_image_quality(pixel_array)
        
        logger.info("Quality gate validation passed")
        return True

