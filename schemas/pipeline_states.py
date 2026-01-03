"""Pydantic schemas for pipeline intermediate states."""

from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime

import numpy as np
from pydantic import BaseModel, Field, field_validator


class ValidatedDICOM(BaseModel):
    """Validated DICOM data structure."""
    
    dicom_path: str = Field(..., description="Path to DICOM file")
    pixel_array_shape: Tuple[int, ...] = Field(..., description="Shape of pixel array")
    pixel_spacing: Tuple[float, float] = Field(..., description="Pixel spacing (row, col) in mm")
    metadata: Dict[str, Any] = Field(..., description="DICOM metadata")
    validation_timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of validation"
    )
    
    class Config:
        """Pydantic configuration."""
        arbitrary_types_allowed = True


class SegmentationResult(BaseModel):
    """Segmentation model output."""
    
    mask_shape: Tuple[int, ...] = Field(..., description="Shape of segmentation mask")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Segmentation confidence")
    num_pixels: int = Field(..., ge=0, description="Number of segmented pixels")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of segmentation"
    )
    
    class Config:
        """Pydantic configuration."""
        arbitrary_types_allowed = True


class LandmarkResult(BaseModel):
    """Landmark detection model output."""
    
    landmarks: List[Tuple[float, float, float]] = Field(
        ...,
        description="List of (x, y, confidence) tuples"
    )
    num_landmarks: int = Field(..., ge=0, description="Number of detected landmarks")
    average_confidence: float = Field(..., ge=0.0, le=1.0, description="Average confidence")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of landmark detection"
    )
    
    @field_validator('landmarks')
    @classmethod
    def validate_landmarks(cls, v: List[Tuple[float, float, float]]) -> List[Tuple[float, float, float]]:
        """Validate landmark format."""
        for landmark in v:
            if len(landmark) != 3:
                raise ValueError(f"Landmark must be (x, y, confidence) tuple, got {landmark}")
            x, y, conf = landmark
            if not (0.0 <= conf <= 1.0):
                raise ValueError(f"Confidence must be between 0 and 1, got {conf}")
        return v
    
    class Config:
        """Pydantic configuration."""
        arbitrary_types_allowed = True

