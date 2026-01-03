"""MLOps API endpoints for model management and evaluation."""

import logging
from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form
from pydantic import BaseModel

from mlops import ModelRegistry, EvaluationEngine, ExperimentTracker
from mlops.model_registry import ModelMetrics, ModelVersion as ModelVersionData
from utils.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1", tags=["mlops"])

# Initialize MLOps components
model_registry = ModelRegistry(storage_path="./model_registry")
evaluation_engine = EvaluationEngine()
experiment_tracker = ExperimentTracker(storage_path="./experiments")


# Pydantic models for API
class ModelMetricsSchema(BaseModel):
    dice_score: float = 0.0
    iou: float = 0.0
    accuracy: float = 0.0
    inference_time_ms: float = 0.0


class ModelVersionSchema(BaseModel):
    id: str
    name: str
    version: str
    created_at: str
    is_active: bool
    metrics: ModelMetricsSchema
    description: str = ""


class EvaluationResultSchema(BaseModel):
    model_id: str
    dataset_name: str
    dice_score: float
    iou: float
    accuracy: float
    inference_time_ms: float
    samples_evaluated: int
    failed_samples: int
    created_at: str


class TestRunRequest(BaseModel):
    model_id: str
    dataset_path: str


class TestRunStatus(BaseModel):
    id: str
    model_id: str
    status: str  # pending, running, completed, failed
    progress: float
    total_samples: int
    completed_samples: int
    started_at: str
    completed_at: Optional[str] = None
    results: Optional[EvaluationResultSchema] = None


# Mock test runs for demo
test_runs = {}


@router.get("/models", response_model=List[ModelVersionSchema])
async def list_models():
    """List all registered model versions."""
    logger.info("GET /models - listing all models")
    
    models = model_registry.list_all()
    
    return [
        ModelVersionSchema(
            id=m.id,
            name=m.name,
            version=m.version,
            created_at=m.created_at,
            is_active=m.is_active,
            metrics=ModelMetricsSchema(
                dice_score=m.metrics.dice_score,
                iou=m.metrics.iou,
                accuracy=m.metrics.accuracy,
                inference_time_ms=m.metrics.inference_time_ms,
            ),
            description=m.description,
        )
        for m in models
    ]


@router.post("/models/upload", response_model=ModelVersionSchema)
async def upload_model(
    file: UploadFile = File(...),
    name: str = Form(...),
    version: str = Form(...),
    description: str = Form(""),
):
    """Upload a new model version."""
    logger.info(f"POST /models/upload - name={name}, version={version}")
    
    try:
        # Save uploaded file temporarily
        import tempfile
        import shutil
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pt") as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name
        
        # Register model
        model = model_registry.register(
            name=name,
            version=version,
            model_path=tmp_path,
            description=description,
        )
        
        return ModelVersionSchema(
            id=model.id,
            name=model.name,
            version=model.version,
            created_at=model.created_at,
            is_active=model.is_active,
            metrics=ModelMetricsSchema(
                dice_score=model.metrics.dice_score,
                iou=model.metrics.iou,
                accuracy=model.metrics.accuracy,
                inference_time_ms=model.metrics.inference_time_ms,
            ),
            description=model.description,
        )
    except Exception as e:
        logger.error(f"Failed to upload model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload model: {str(e)}",
        )


@router.post("/models/{model_id}/activate", response_model=ModelVersionSchema)
async def activate_model(model_id: str):
    """Activate a model version."""
    logger.info(f"POST /models/{model_id}/activate")
    
    try:
        model = model_registry.activate(model_id)
        
        return ModelVersionSchema(
            id=model.id,
            name=model.name,
            version=model.version,
            created_at=model.created_at,
            is_active=model.is_active,
            metrics=ModelMetricsSchema(
                dice_score=model.metrics.dice_score,
                iou=model.metrics.iou,
                accuracy=model.metrics.accuracy,
                inference_time_ms=model.metrics.inference_time_ms,
            ),
            description=model.description,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.delete("/models/{model_id}")
async def delete_model(model_id: str):
    """Delete a model version."""
    logger.info(f"DELETE /models/{model_id}")
    
    if model_registry.delete(model_id):
        return {"status": "deleted", "model_id": model_id}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model not found: {model_id}",
        )


@router.get("/metrics/{model_id}", response_model=ModelMetricsSchema)
async def get_model_metrics(model_id: str):
    """Get metrics for a model version."""
    logger.info(f"GET /metrics/{model_id}")
    
    model = model_registry.get(model_id)
    if model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model not found: {model_id}",
        )
    
    return ModelMetricsSchema(
        dice_score=model.metrics.dice_score,
        iou=model.metrics.iou,
        accuracy=model.metrics.accuracy,
        inference_time_ms=model.metrics.inference_time_ms,
    )


@router.post("/evaluate", response_model=TestRunStatus)
async def start_evaluation(request: TestRunRequest):
    """Start an evaluation run."""
    logger.info(f"POST /evaluate - model_id={request.model_id}")
    
    import uuid
    
    run_id = f"run-{uuid.uuid4().hex[:8]}"
    
    # Create test run entry (mock for demo)
    test_runs[run_id] = {
        'id': run_id,
        'model_id': request.model_id,
        'status': 'running',
        'progress': 0.0,
        'total_samples': 100,
        'completed_samples': 0,
        'started_at': datetime.utcnow().isoformat(),
        'completed_at': None,
        'results': None,
    }
    
    # In production, this would be an async task
    # For demo, we return immediately with "running" status
    
    return TestRunStatus(**test_runs[run_id])


@router.get("/test-runs/{run_id}", response_model=TestRunStatus)
async def get_test_run_status(run_id: str):
    """Get status of a test run."""
    logger.info(f"GET /test-runs/{run_id}")
    
    if run_id not in test_runs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Test run not found: {run_id}",
        )
    
    return TestRunStatus(**test_runs[run_id])


@router.get("/files")
async def list_files(directory: str = "/app/data"):
    """List DICOM files in a directory."""
    logger.info(f"GET /files - directory={directory}")
    
    from pathlib import Path
    
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return []
        
        files = [
            str(f) for f in dir_path.iterdir()
            if f.is_file() and f.suffix.lower() in ['.dcm', '.dicom']
        ]
        
        return sorted(files)
    except Exception as e:
        logger.error(f"Failed to list files: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list files: {str(e)}",
        )

