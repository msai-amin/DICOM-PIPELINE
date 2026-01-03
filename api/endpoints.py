"""API endpoint handlers for DICOM pipeline."""

import logging
import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from ingestion import load_dicom, extract_pixel_array, get_metadata, scrub_pii
from validation import QualityGate, MissingPixelSpacingError, ImageQualityError
from models import SegmentationModel, LandmarkDetectionModel
from geometry import GeometryEngine
from schemas.measurement_result import MeasurementResult, LandmarkPoint
from utils.logging_config import get_logger, get_audit_logger

logger = get_logger(__name__)
audit_logger = get_audit_logger()

router = APIRouter(prefix="/api/v1", tags=["dicom"])


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "dicom-pipeline"}


class AnalyzeRequest(BaseModel):
    """Request model for /analyze endpoint."""
    
    dicom_path: str
    mock_mode: bool = True


class ValidateRequest(BaseModel):
    """Request model for /validate endpoint."""
    
    dicom_path: str


class ProcessRequest(BaseModel):
    """Request model for /process endpoint."""
    
    dicom_path: str
    mock_mode: bool = True


class MeasurementsRequest(BaseModel):
    """Request model for /measurements endpoint."""
    
    landmarks: list[tuple[float, float, float]]
    pixel_spacing: tuple[float, float]


def run_full_pipeline(dicom_path: str, mock_mode: bool = True) -> MeasurementResult:
    """
    Run the full DICOM analysis pipeline.
    
    Args:
        dicom_path: Path to DICOM file
        mock_mode: Whether to use mock inference
        
    Returns:
        MeasurementResult with all measurements
    """
    request_id = str(uuid.uuid4())
    logger.info(f"[{request_id}] Starting full pipeline for DICOM: {dicom_path}")
    audit_logger.info(
        f"Pipeline started",
        extra={"request_id": request_id, "dicom_path": dicom_path, "pipeline_step": "start"}
    )
    
    try:
        # Step 1: Ingestion
        logger.info(f"[{request_id}] Step 1: Loading DICOM file")
        ds = load_dicom(dicom_path)
        pixel_array = extract_pixel_array(ds)
        metadata = get_metadata(ds)
        
        # Scrub PII
        anonymized_ds = scrub_pii(ds)
        anonymized_metadata = get_metadata(anonymized_ds)
        
        audit_logger.info(
            f"DICOM loaded and PII scrubbed",
            extra={"request_id": request_id, "pipeline_step": "ingestion"}
        )
        
        # Step 2: Validation
        logger.info(f"[{request_id}] Step 2: Validating DICOM")
        quality_gate = QualityGate()
        quality_gate.validate(ds, pixel_array)
        pixel_spacing = quality_gate.get_pixel_spacing(ds)
        
        audit_logger.info(
            f"Quality gate passed",
            extra={"request_id": request_id, "pipeline_step": "validation"}
        )
        
        # Step 3: Model Inference
        logger.info(f"[{request_id}] Step 3: Running model inference")
        segmentation_model = SegmentationModel(mock_mode=mock_mode)
        mask, seg_confidence = segmentation_model.predict(pixel_array)
        
        landmark_model = LandmarkDetectionModel(mock_mode=mock_mode)
        landmarks = landmark_model.predict(pixel_array, mask)
        
        audit_logger.info(
            f"Model inference completed",
            extra={
                "request_id": request_id,
                "pipeline_step": "inference",
                "num_landmarks": len(landmarks),
            }
        )
        
        # Step 4: Geometry Calculations
        logger.info(f"[{request_id}] Step 4: Calculating measurements")
        geometry_engine = GeometryEngine(pixel_spacing)
        
        # Calculate angles
        acetabular_angle = geometry_engine.calculate_acetabular_angle(landmarks)
        transischial_angle = geometry_engine.calculate_transischial_angle(landmarks)
        
        # Calculate distances
        if len(landmarks) >= 6:
            ischial_left = (landmarks[4][0], landmarks[4][1])
            ischial_right = (landmarks[5][0], landmarks[5][1])
            ischial_distance_mm = geometry_engine.calculate_distance_mm(ischial_left, ischial_right)
        else:
            ischial_distance_mm = 0.0
        
        # Convert landmarks to LandmarkPoint schema
        landmark_points = []
        for i, (x, y, conf) in enumerate(landmarks):
            x_mm = x * pixel_spacing[1]
            y_mm = y * pixel_spacing[0]
            landmark_points.append(
                LandmarkPoint(
                    x=x,
                    y=y,
                    confidence=conf,
                    label=f"landmark_{i}",
                    x_mm=x_mm,
                    y_mm=y_mm,
                )
            )
        
        # Calculate Dice score (mock for now)
        dice_score = 0.85 + (seg_confidence - 0.85) * 0.1
        
        # Create measurement result
        physical_measurements = {
            "acetabular_angle_degrees": acetabular_angle,
            "transischial_angle_degrees": transischial_angle,
            "ischial_distance_mm": ischial_distance_mm,
        }
        
        result = MeasurementResult(
            dice_score=dice_score,
            confidence=seg_confidence,
            physical_measurements=physical_measurements,
            landmarks=landmark_points,
            dicom_metadata=anonymized_metadata,
            processing_info={
                "request_id": request_id,
                "mock_mode": mock_mode,
                "pixel_spacing": pixel_spacing,
            },
        )
        
        audit_logger.info(
            f"Pipeline completed successfully",
            extra={"request_id": request_id, "pipeline_step": "complete"}
        )
        
        logger.info(f"[{request_id}] Pipeline completed successfully")
        
        return result
        
    except (MissingPixelSpacingError, ImageQualityError) as e:
        logger.error(f"[{request_id}] Validation error: {str(e)}")
        audit_logger.error(
            f"Validation error: {str(e)}",
            extra={"request_id": request_id, "pipeline_step": "validation"}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"[{request_id}] Pipeline error: {str(e)}", exc_info=True)
        audit_logger.error(
            f"Pipeline error: {str(e)}",
            extra={"request_id": request_id, "pipeline_step": "error"}
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Pipeline error: {str(e)}",
        )


@router.post("/analyze", response_model=MeasurementResult)
async def analyze_dicom(request: AnalyzeRequest):
    """
    Full pipeline endpoint: ingest, validate, process, and measure.
    
    This endpoint runs the complete pipeline and returns surgical measurements.
    """
    logger.info(f"POST /analyze - dicom_path={request.dicom_path}, mock_mode={request.mock_mode}")
    
    try:
        result = run_full_pipeline(request.dicom_path, mock_mode=request.mock_mode)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in /analyze: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}",
        )


@router.post("/validate")
async def validate_dicom(request: ValidateRequest):
    """
    Validation endpoint: check DICOM quality and pixel spacing.
    
    Returns validation status and pixel spacing information.
    """
    logger.info(f"POST /validate - dicom_path={request.dicom_path}")
    
    try:
        ds = load_dicom(request.dicom_path)
        pixel_array = extract_pixel_array(ds)
        
        quality_gate = QualityGate()
        quality_gate.validate(ds, pixel_array)
        pixel_spacing = quality_gate.get_pixel_spacing(ds)
        
        return {
            "status": "valid",
            "pixel_spacing": pixel_spacing,
            "image_shape": pixel_array.shape,
        }
    except (MissingPixelSpacingError, ImageQualityError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Validation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Validation error: {str(e)}",
        )


@router.post("/process", response_model=MeasurementResult)
async def process_dicom(request: ProcessRequest):
    """
    Processing endpoint: validation + inference + geometry calculations.
    
    Similar to /analyze but explicitly excludes final measurement formatting.
    """
    logger.info(f"POST /process - dicom_path={request.dicom_path}, mock_mode={request.mock_mode}")
    
    try:
        result = run_full_pipeline(request.dicom_path, mock_mode=request.mock_mode)
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Processing error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Processing error: {str(e)}",
        )


@router.get("/dicom-image")
async def get_dicom_image(dicom_path: str):
    """
    Get DICOM image as PNG for display in frontend.
    
    Query parameter: dicom_path - path to DICOM file
    Returns the DICOM pixel array as a PNG image.
    """
    from fastapi.responses import Response
    import io
    from PIL import Image
    import numpy as np
    
    logger.info(f"GET /dicom-image - dicom_path={dicom_path}")
    
    try:
        # Load DICOM
        ds = load_dicom(dicom_path)
        pixel_array = extract_pixel_array(ds)
        
        # Normalize pixel array to 0-255
        if pixel_array.max() > pixel_array.min():
            normalized = ((pixel_array - pixel_array.min()) / (pixel_array.max() - pixel_array.min()) * 255).astype(np.uint8)
        else:
            normalized = pixel_array.astype(np.uint8)
        
        # Convert to PIL Image
        img = Image.fromarray(normalized, mode='L')  # Grayscale
        
        # Convert to PNG bytes
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        return Response(
            content=img_bytes.read(),
            media_type="image/png",
            headers={
                "Cache-Control": "no-cache",
                "Content-Disposition": "inline",
            }
        )
        
    except Exception as e:
        logger.error(f"Error serving DICOM image: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error loading DICOM image: {str(e)}",
        )


@router.post("/measurements")
async def calculate_measurements(request: MeasurementsRequest):
    """
    Geometry calculations endpoint: calculate angles and distances from landmarks.
    
    Requires landmarks and pixel spacing as input.
    """
    logger.info(f"POST /measurements - {len(request.landmarks)} landmarks")
    
    try:
        geometry_engine = GeometryEngine(request.pixel_spacing)
        
        # Calculate angles
        acetabular_angle = geometry_engine.calculate_acetabular_angle(request.landmarks)
        transischial_angle = geometry_engine.calculate_transischial_angle(request.landmarks)
        
        # Calculate distances
        if len(request.landmarks) >= 6:
            ischial_left = (request.landmarks[4][0], request.landmarks[4][1])
            ischial_right = (request.landmarks[5][0], request.landmarks[5][1])
            ischial_distance_mm = geometry_engine.calculate_distance_mm(ischial_left, ischial_right)
        else:
            ischial_distance_mm = 0.0
        
        return {
            "acetabular_angle_degrees": acetabular_angle,
            "transischial_angle_degrees": transischial_angle,
            "ischial_distance_mm": ischial_distance_mm,
        }
    except Exception as e:
        logger.error(f"Measurement calculation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Measurement calculation error: {str(e)}",
        )

