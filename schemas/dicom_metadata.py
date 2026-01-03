"""Pydantic schemas for DICOM metadata."""

from typing import Optional, List, Dict, Any, Tuple
from pydantic import BaseModel, Field


class PixelSpacingInfo(BaseModel):
    """Pixel spacing information schema."""
    
    row_spacing_mm: float = Field(..., gt=0, description="Row spacing in mm")
    column_spacing_mm: float = Field(..., gt=0, description="Column spacing in mm")
    source: str = Field(..., description="Source tag: 'ImagerPixelSpacing' or 'PixelSpacing'")
    
    def to_tuple(self) -> Tuple[float, float]:
        """Convert to tuple format."""
        return (self.row_spacing_mm, self.column_spacing_mm)


class DICOMMetadata(BaseModel):
    """Structured DICOM metadata schema."""
    
    sop_instance_uid: Optional[str] = Field(None, description="SOP Instance UID")
    study_instance_uid: Optional[str] = Field(None, description="Study Instance UID")
    series_instance_uid: Optional[str] = Field(None, description="Series Instance UID")
    modality: Optional[str] = Field(None, description="Modality")
    manufacturer: Optional[str] = Field(None, description="Manufacturer")
    manufacturer_model_name: Optional[str] = Field(None, description="Manufacturer Model Name")
    study_date: Optional[str] = Field(None, description="Study Date")
    study_time: Optional[str] = Field(None, description="Study Time")
    series_number: Optional[str] = Field(None, description="Series Number")
    instance_number: Optional[str] = Field(None, description="Instance Number")
    rows: Optional[int] = Field(None, gt=0, description="Image rows")
    columns: Optional[int] = Field(None, gt=0, description="Image columns")
    bits_allocated: Optional[int] = Field(None, description="Bits Allocated")
    bits_stored: Optional[int] = Field(None, description="Bits Stored")
    pixel_spacing: Optional[PixelSpacingInfo] = Field(None, description="Pixel spacing information")
    imager_pixel_spacing: Optional[PixelSpacingInfo] = Field(None, description="Imager pixel spacing information")
    slice_thickness: Optional[float] = Field(None, description="Slice Thickness")
    kvp: Optional[float] = Field(None, description="KVP")
    exposure: Optional[float] = Field(None, description="Exposure")
    window_center: Optional[float] = Field(None, description="Window Center")
    window_width: Optional[float] = Field(None, description="Window Width")
    raw_metadata: Optional[Dict[str, Any]] = Field(None, description="Raw metadata dictionary")
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "sop_instance_uid": "1.2.840.113619.2.55.3.1234567890.123.1234567890123.123456",
                "modality": "CR",
                "rows": 1024,
                "columns": 1024,
                "pixel_spacing": {
                    "row_spacing_mm": 0.5,
                    "column_spacing_mm": 0.5,
                    "source": "PixelSpacing",
                },
            }
        }

