"""FastAPI application for DICOM pipeline."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from utils.logging_config import setup_logging, get_logger

# Setup logging
setup_logging(log_level="INFO", json_format=False)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    # Startup
    logger.info("Starting DICOM Pipeline API")
    yield
    # Shutdown
    logger.info("Shutting down DICOM Pipeline API")


# Create FastAPI app
app = FastAPI(
    title="DICOM Radiographic Image Analysis Pipeline",
    description="Production-ready pipeline for radiographic image analysis with surgical measurements",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import endpoints
from . import endpoints  # noqa: E402

# Include routers
app.include_router(endpoints.router)

# Import MLOps endpoints (optional - may fail if dependencies missing)
try:
    from . import endpoints_mlops  # noqa: E402
    app.include_router(endpoints_mlops.router)
    logger.info("MLOps endpoints loaded successfully")
except Exception as e:
    logger.warning(f"MLOps endpoints not available: {e}")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "DICOM Pipeline API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "api": "/api/v1"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "dicom-pipeline"}

