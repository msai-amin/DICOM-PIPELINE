# DICOM Radiographic Image Analysis Pipeline

A production-ready, modular Python pipeline for radiographic image analysis that processes DICOM files and outputs surgical measurements. Similar to Torus Biomedical's ConfirMap system.

## Features

- **Modular Architecture**: Clean separation of concerns across ingestion, validation, inference, and geometry modules
- **DICOM Processing**: Full support for DICOM file loading, pixel extraction, and metadata handling
- **PII Scrubbing**: Automatic removal of personally identifiable information for compliance
- **Quality Gates**: Comprehensive validation including pixel spacing checks and image quality assessment
- **Mock Inference**: Realistic mock models for testing without GPU requirements
- **Surgical Measurements**: Angle calculations (acetabular, transischial) and distance measurements in millimeters
- **FastAPI API**: RESTful API with multiple endpoints for different pipeline stages
- **Audit Logging**: Comprehensive logging for medical compliance and audit trails
- **Type Safety**: Full type hints and Pydantic v2 validation throughout

## Project Structure

```
DICOM-PIPELINE/
├── ingestion/          # DICOM loading and PII scrubbing
├── validation/         # Quality gates and image analysis
├── models/             # Inference wrappers (segmentation, landmarks)
├── geometry/           # Pixel-to-mm conversion and angle calculations
├── schemas/            # Pydantic v2 data validation schemas
├── api/                # FastAPI application and endpoints
├── utils/              # Logging and utility functions
├── main.py             # CLI entry point
├── Dockerfile          # Docker container definition
└── requirements.txt    # Python dependencies
```

## Installation

### Local Development

1. Clone the repository:
```bash
git clone <repository-url>
cd DICOM-PIPELINE
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Docker

Build the Docker image:
```bash
docker build -t dicom-pipeline .
```

Run the container:
```bash
docker run -p 8000:8000 dicom-pipeline
```

## Usage

### CLI Usage

Run the pipeline from command line:

```bash
# Basic usage (mock mode)
python main.py /path/to/dicom.dcm

# Save output to file
python main.py /path/to/dicom.dcm --output results.json

# With custom log level
python main.py /path/to/dicom.dcm --log-level DEBUG
```

### API Usage

Start the FastAPI server:
```bash
uvicorn api.main:app --reload
```

The API will be available at `http://localhost:8000`

#### Endpoints

**Full Pipeline** (`POST /api/v1/analyze`):
```json
{
  "dicom_path": "/path/to/dicom.dcm",
  "mock_mode": true
}
```

**Validation Only** (`POST /api/v1/validate`):
```json
{
  "dicom_path": "/path/to/dicom.dcm"
}
```

**Processing** (`POST /api/v1/process`):
```json
{
  "dicom_path": "/path/to/dicom.dcm",
  "mock_mode": true
}
```

**Measurements** (`POST /api/v1/measurements`):
```json
{
  "landmarks": [[x1, y1, conf1], [x2, y2, conf2], ...],
  "pixel_spacing": [row_spacing, col_spacing]
}
```

#### API Documentation

Interactive API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Pipeline Flow

1. **Ingestion**: Load DICOM file, extract pixel array, scrub PII
2. **Validation**: Check pixel spacing, validate image quality
3. **Inference**: Run segmentation and landmark detection models
4. **Geometry**: Calculate angles and distances in physical units
5. **Output**: Generate MeasurementResult JSON compatible with DICOM GSPS

## Output Format

The pipeline outputs a `MeasurementResult` JSON with:
- `dice_score`: Segmentation quality metric (0-1)
- `confidence`: Overall confidence score (0-1)
- `physical_measurements`: Dictionary of angles (degrees) and distances (mm)
- `landmarks`: List of detected landmarks with pixel and mm coordinates
- `timestamp`: Processing timestamp
- `dicom_metadata`: Anonymized DICOM metadata

Example output:
```json
{
  "dice_score": 0.92,
  "confidence": 0.89,
  "physical_measurements": {
    "acetabular_angle_degrees": 45.2,
    "transischial_angle_degrees": 2.1,
    "ischial_distance_mm": 120.5
  },
  "landmarks": [...],
  "timestamp": "2024-01-15T10:30:00Z",
  "dicom_metadata": {...}
}
```

## Configuration

### Environment Variables

- `MOCK_MODE`: Set to `"true"` to enable mock inference (default: `true`)
- `LOG_LEVEL`: Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`)

### Logging

Logs are configured in `utils/logging_config.py`. By default:
- Console output with formatted messages
- Optional file logging
- Separate audit log for compliance

## Development

### Adding Real Models

To integrate real ML models:

1. Update `models/segmentation.py` and `models/landmark_detection.py`
2. Implement the `predict()` method with actual model inference
3. Set `MOCK_MODE=false` or pass `mock_mode=False` to model constructors

### Extending Measurements

To add new measurements:

1. Add calculation methods to `geometry/angle_calculator.py`
2. Update the pipeline in `api/endpoints.py` to include new measurements
3. Update `schemas/measurement_result.py` if new fields are needed

## Testing

Run with a sample DICOM file:
```bash
python main.py sample.dcm --output test_results.json
```

## Medical Compliance

- All PII is automatically scrubbed from DICOM metadata
- Comprehensive audit logging for traceability
- Quality gates ensure measurement accuracy
- Output format compatible with DICOM GSPS generators

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

