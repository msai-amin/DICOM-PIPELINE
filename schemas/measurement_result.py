"""Pydantic schemas for measurement results."""

from datetime import datetime
from typing import Dict, List, Any, Optional

from pydantic import BaseModel, Field, field_validator


class LandmarkPoint(BaseModel):
    """Individual landmark point with coordinates and metadata."""
    
    x: float = Field(..., description="X coordinate in pixels")
    y: float = Field(..., description="Y coordinate in pixels")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    label: Optional[str] = Field(None, description="Landmark label/name")
    x_mm: Optional[float] = Field(None, description="X coordinate in millimeters")
    y_mm: Optional[float] = Field(None, description="Y coordinate in millimeters")


class MeasurementResult(BaseModel):
    """Final measurement result schema compatible with DICOM GSPS."""
    
    dice_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Dice coefficient for segmentation quality (0-1)"
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Overall confidence score (0-1)"
    )
    physical_measurements: Dict[str, float] = Field(
        ...,
        description="Physical measurements in millimeters and degrees"
    )
    landmarks: List[LandmarkPoint] = Field(
        ...,
        description="Detected anatomical landmarks with coordinates"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of measurement"
    )
    dicom_metadata: Dict[str, Any] = Field(
        ...,
        description="Anonymized DICOM metadata"
    )
    processing_info: Optional[Dict[str, Any]] = Field(
        None,
        description="Additional processing information"
    )
    
    @field_validator('physical_measurements')
    @classmethod
    def validate_physical_measurements(cls, v: Dict[str, float]) -> Dict[str, float]:
        """Validate physical measurements.
        
        Angles can be negative (representing direction), but distances must be non-negative.
        """
        for key, value in v.items():
            # Distances must be non-negative
            if '_mm' in key or 'distance' in key.lower():
                if value < 0:
                    raise ValueError(f"Distance measurement '{key}' must be non-negative, got {value}")
            # Angles can be negative, but should be reasonable (between -180 and 180 degrees)
            elif 'angle' in key.lower():
                if abs(value) > 180:
                    raise ValueError(f"Angle measurement '{key}' must be between -180 and 180 degrees, got {value}")
        return v
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "dice_score": 0.92,
                "confidence": 0.89,
                "physical_measurements": {
                    "acetabular_angle": 45.2,
                    "transischial_angle": 2.1,
                    "ischial_distance_mm": 120.5,
                },
                "landmarks": [
                    {
                        "x": 512.0,
                        "y": 384.0,
                        "confidence": 0.93,
                        "label": "acetabular_superior",
                        "x_mm": 256.0,
                        "y_mm": 192.0,
                    }
                ],
                "timestamp": "2024-01-15T10:30:00Z",
                "dicom_metadata": {
                    "Modality": "CR",
                    "Rows": 1024,
                    "Columns": 1024,
                },
            }
        }

