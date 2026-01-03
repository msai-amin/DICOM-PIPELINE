"""CLI entry point for DICOM pipeline testing."""

import argparse
import json
import sys
from pathlib import Path

from ingestion import load_dicom, extract_pixel_array, get_metadata, scrub_pii
from validation import QualityGate, MissingPixelSpacingError, ImageQualityError
from models import SegmentationModel, LandmarkDetectionModel
from geometry import GeometryEngine
from schemas.measurement_result import MeasurementResult, LandmarkPoint
from utils.logging_config import setup_logging, get_logger


def run_pipeline(dicom_path: str, mock_mode: bool = True, output_file: str = None):
    """
    Run the full DICOM analysis pipeline from command line.
    
    Args:
        dicom_path: Path to DICOM file
        mock_mode: Whether to use mock inference
        output_file: Optional path to save JSON output
    """
    logger = get_logger(__name__)
    
    logger.info(f"Starting DICOM pipeline for: {dicom_path}")
    logger.info(f"Mock mode: {mock_mode}")
    
    try:
        # Step 1: Ingestion
        logger.info("Step 1: Loading DICOM file")
        ds = load_dicom(dicom_path)
        pixel_array = extract_pixel_array(ds)
        metadata = get_metadata(ds)
        
        # Scrub PII
        anonymized_ds = scrub_pii(ds)
        anonymized_metadata = get_metadata(anonymized_ds)
        
        logger.info("DICOM loaded and PII scrubbed")
        
        # Step 2: Validation
        logger.info("Step 2: Validating DICOM")
        quality_gate = QualityGate()
        quality_gate.validate(ds, pixel_array)
        pixel_spacing = quality_gate.get_pixel_spacing(ds)
        
        logger.info(f"Quality gate passed. Pixel spacing: {pixel_spacing}")
        
        # Step 3: Model Inference
        logger.info("Step 3: Running model inference")
        segmentation_model = SegmentationModel(mock_mode=mock_mode)
        mask, seg_confidence = segmentation_model.predict(pixel_array)
        
        landmark_model = LandmarkDetectionModel(mock_mode=mock_mode)
        landmarks = landmark_model.predict(pixel_array, mask)
        
        logger.info(f"Model inference completed. Detected {len(landmarks)} landmarks")
        
        # Step 4: Geometry Calculations
        logger.info("Step 4: Calculating measurements")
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
                "mock_mode": mock_mode,
                "pixel_spacing": pixel_spacing,
            },
        )
        
        # Output results
        result_dict = result.model_dump(mode="json")
        result_json = json.dumps(result_dict, indent=2, default=str)
        
        if output_file:
            output_path = Path(output_file)
            output_path.write_text(result_json)
            logger.info(f"Results saved to: {output_file}")
        else:
            print(result_json)
        
        logger.info("Pipeline completed successfully")
        return result
        
    except (MissingPixelSpacingError, ImageQualityError) as e:
        logger.error(f"Validation error: {str(e)}")
        print(f"ERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline error: {str(e)}", exc_info=True)
        print(f"ERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="DICOM Radiographic Image Analysis Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        "dicom_path",
        type=str,
        help="Path to DICOM file",
    )
    
    parser.add_argument(
        "--mock",
        action="store_true",
        default=True,
        help="Use mock inference mode (default: True)",
    )
    
    parser.add_argument(
        "--no-mock",
        action="store_false",
        dest="mock",
        help="Disable mock inference mode (requires real models)",
    )
    
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output file path for JSON results (default: stdout)",
    )
    
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        help="Logging level (default: INFO)",
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(log_level=args.log_level, json_format=False)
    
    # Run pipeline
    run_pipeline(
        dicom_path=args.dicom_path,
        mock_mode=args.mock,
        output_file=args.output,
    )


if __name__ == "__main__":
    main()

