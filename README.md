# DICOM Radiographic Image Analysis Pipeline

A production-ready, modular Python pipeline for radiographic image analysis that processes DICOM files and outputs surgical measurements. Features a modern React-based UI for both surgeons and developers.

## Features

### Backend Pipeline
- **Modular Architecture**: Clean separation of concerns across ingestion, validation, inference, and geometry modules
- **DICOM Processing**: Full support for DICOM file loading, pixel extraction, and metadata handling
- **PII Scrubbing**: Automatic removal of personally identifiable information for compliance
- **Quality Gates**: Comprehensive validation including pixel spacing checks and image quality assessment
- **U-Net Segmentation**: PyTorch U-Net model for medical image segmentation
- **Surgical Measurements**: Angle calculations (acetabular, transischial) and distance measurements in millimeters
- **FastAPI API**: RESTful API with multiple endpoints for different pipeline stages
- **MLOps Infrastructure**: Model registry, evaluation engine, and experiment tracking

### Frontend UI/UX
- **Surgeon Dashboard**: DICOM viewing, measurement display, 2D/3D visualization
- **Developer Portal**: Model management, test runner, validation dashboard, metrics viewer
- **3D Reconstruction**: Three.js-powered 3D bone visualization
- **Offline Support**: Service worker for OR (Operating Room) reliability
- **Responsive Design**: Works on desktop and tablet devices

## Project Structure

```
DICOM-PIPELINE/
├── frontend/               # React TypeScript application
│   ├── src/
│   │   ├── components/
│   │   │   ├── shared/     # DicomViewer, MeasurementOverlay, ThreeDRenderer
│   │   │   ├── developer/  # ModelManager, TestRunner, ValidationDashboard
│   │   │   └── surgeon/    # CaseViewer, MeasurementPanel
│   │   ├── pages/          # SurgeonDashboard, DeveloperPortal
│   │   ├── hooks/          # Custom React hooks
│   │   └── services/       # API clients
│   └── Dockerfile
├── ingestion/              # DICOM loading and PII scrubbing
├── validation/             # Quality gates and image analysis
├── models/                 # ML models
│   ├── unet/               # U-Net architecture and inference
│   └── reconstruction/     # 3D reconstruction
├── geometry/               # Pixel-to-mm conversion and angle calculations
├── schemas/                # Pydantic v2 data validation schemas
├── api/                    # FastAPI application and endpoints
├── mlops/                  # Model registry, evaluation, experiment tracking
├── utils/                  # Logging and utility functions
├── docker-compose.yml      # Multi-container deployment
└── docker-compose.local.yml # Local/OR deployment
```

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Clone the repository
git clone https://github.com/msai-amin/DICOM-PIPELINE.git
cd DICOM-PIPELINE

# Start all services
docker-compose up -d

# Access the UI
# Frontend: http://localhost:3000
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Local Development

#### Backend
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start API server
uvicorn api.main:app --reload
```

#### Frontend
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## Deployment Options

### Cloud Deployment

Use `docker-compose.yml` for cloud environments with horizontal scaling:

```bash
docker-compose up -d
```

### Local/OR Deployment

Use `docker-compose.local.yml` for offline-capable OR deployment:

```bash
# Set your DICOM data path
export DICOM_DATA_PATH=/path/to/dicom/files

# Start services
docker-compose -f docker-compose.local.yml up -d
```

Features for OR environment:
- Works fully offline once images are built
- Quick startup (health checks every 10s)
- Service worker caches app shell
- High contrast dark theme reduces eye strain

## API Endpoints

### Pipeline Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/analyze` | POST | Full pipeline (load → validate → segment → measure) |
| `/api/v1/validate` | POST | Validation only |
| `/api/v1/process` | POST | Validation + inference + geometry |
| `/api/v1/measurements` | POST | Geometry calculations only |

### MLOps Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/models` | GET | List all model versions |
| `/api/v1/models/upload` | POST | Upload new model version |
| `/api/v1/models/{id}/activate` | POST | Activate a model |
| `/api/v1/evaluate` | POST | Start evaluation run |
| `/api/v1/metrics/{model_id}` | GET | Get model metrics |

## UI/UX Features

### Surgeon Dashboard

![Surgeon Dashboard](docs/surgeon-dashboard.png)

- **DICOM Viewer**: Pan, zoom, and inspect radiographs
- **Landmark Overlay**: Visual markers for detected anatomical landmarks
- **Measurement Display**: Real-time surgical measurements (angles, distances)
- **3D Reconstruction**: Interactive 3D bone visualization
- **Case History**: Compare current and previous cases
- **PDF Export**: Generate surgical reports

### Developer Portal

![Developer Portal](docs/developer-portal.png)

- **Model Registry**: Upload, version, and activate models
- **Test Runner**: Run validation tests on model versions
- **Validation Dashboard**: Compare model performance metrics
- **Metrics Viewer**: Real-time system monitoring

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MOCK_MODE` | Enable mock inference | `true` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `DICOM_DATA_PATH` | Path to DICOM files | `./data` |

## Output Format

The pipeline outputs a `MeasurementResult` JSON:

```json
{
  "dice_score": 0.92,
  "confidence": 0.89,
  "physical_measurements": {
    "acetabular_angle_degrees": 45.2,
    "transischial_angle_degrees": 2.1,
    "ischial_distance_mm": 120.5
  },
  "landmarks": [
    {
      "x": 256, "y": 128,
      "x_mm": 128.0, "y_mm": 64.0,
      "label": "left_acetabulum",
      "confidence": 0.95
    }
  ],
  "timestamp": "2024-01-15T10:30:00Z",
  "processing_info": {
    "request_id": "abc123",
    "mock_mode": false,
    "pixel_spacing": [0.5, 0.5]
  }
}
```

## Medical Compliance

- ✅ Automatic PII scrubbing from DICOM metadata
- ✅ Comprehensive audit logging for traceability
- ✅ Quality gates ensure measurement accuracy
- ✅ Output format compatible with DICOM GSPS generators
- ✅ Offline-capable for OR reliability

## Technology Stack

### Backend
- Python 3.10+
- FastAPI
- PyTorch (U-Net)
- pydicom
- Pydantic v2

### Frontend
- React 18
- TypeScript
- Vite
- TailwindCSS
- Three.js (3D rendering)
- React Query

### Infrastructure
- Docker & Docker Compose
- Nginx (frontend serving)

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
