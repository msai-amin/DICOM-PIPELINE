"""Model registry for version management."""

import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict
import uuid

logger = logging.getLogger(__name__)


@dataclass
class ModelMetrics:
    """Model performance metrics."""
    dice_score: float = 0.0
    iou: float = 0.0
    accuracy: float = 0.0
    inference_time_ms: float = 0.0


@dataclass
class ModelVersion:
    """Model version metadata."""
    id: str
    name: str
    version: str
    created_at: str
    is_active: bool
    metrics: ModelMetrics
    description: str = ""
    file_path: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['metrics'] = asdict(self.metrics)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ModelVersion":
        """Create from dictionary."""
        metrics_data = data.pop('metrics', {})
        metrics = ModelMetrics(**metrics_data)
        return cls(metrics=metrics, **data)


class ModelRegistry:
    """
    Model registry for managing model versions.
    
    Supports:
    - Registering new model versions
    - Activating/deactivating versions
    - Listing all versions
    - Rollback to previous versions
    """
    
    def __init__(self, storage_path: str = "./model_registry"):
        """
        Initialize model registry.
        
        Args:
            storage_path: Path to store model files and metadata
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.metadata_file = self.storage_path / "registry.json"
        self.models_dir = self.storage_path / "models"
        self.models_dir.mkdir(exist_ok=True)
        
        self._load_registry()
        
        logger.info(f"ModelRegistry initialized at {storage_path}")
    
    def _load_registry(self) -> None:
        """Load registry metadata from disk."""
        self.versions: List[ModelVersion] = []
        
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    data = json.load(f)
                    self.versions = [
                        ModelVersion.from_dict(v) for v in data.get('versions', [])
                    ]
                logger.info(f"Loaded {len(self.versions)} model versions from registry")
            except Exception as e:
                logger.error(f"Failed to load registry: {e}")
                self.versions = []
    
    def _save_registry(self) -> None:
        """Save registry metadata to disk."""
        try:
            data = {
                'versions': [v.to_dict() for v in self.versions],
                'updated_at': datetime.utcnow().isoformat(),
            }
            with open(self.metadata_file, 'w') as f:
                json.dump(data, f, indent=2)
            logger.debug("Registry saved to disk")
        except Exception as e:
            logger.error(f"Failed to save registry: {e}")
    
    def register(
        self,
        name: str,
        version: str,
        model_path: str,
        description: str = "",
        metrics: Optional[ModelMetrics] = None,
    ) -> ModelVersion:
        """
        Register a new model version.
        
        Args:
            name: Model name
            version: Version string
            model_path: Path to model file
            description: Optional description
            metrics: Optional performance metrics
            
        Returns:
            Registered ModelVersion
        """
        model_id = f"model-{uuid.uuid4().hex[:8]}"
        
        # Copy model file to registry
        src_path = Path(model_path)
        if src_path.exists():
            dest_path = self.models_dir / f"{model_id}{src_path.suffix}"
            shutil.copy2(src_path, dest_path)
            stored_path = str(dest_path)
        else:
            stored_path = ""
            logger.warning(f"Model file not found: {model_path}")
        
        model_version = ModelVersion(
            id=model_id,
            name=name,
            version=version,
            created_at=datetime.utcnow().isoformat(),
            is_active=False,
            metrics=metrics or ModelMetrics(),
            description=description,
            file_path=stored_path,
        )
        
        self.versions.append(model_version)
        self._save_registry()
        
        logger.info(f"Registered model: {name} v{version} (id: {model_id})")
        
        return model_version
    
    def activate(self, model_id: str) -> ModelVersion:
        """
        Activate a model version (deactivates others).
        
        Args:
            model_id: ID of model to activate
            
        Returns:
            Activated ModelVersion
        """
        activated = None
        
        for version in self.versions:
            if version.id == model_id:
                version.is_active = True
                activated = version
            else:
                version.is_active = False
        
        if activated is None:
            raise ValueError(f"Model not found: {model_id}")
        
        self._save_registry()
        logger.info(f"Activated model: {activated.name} v{activated.version}")
        
        return activated
    
    def deactivate(self, model_id: str) -> ModelVersion:
        """Deactivate a model version."""
        for version in self.versions:
            if version.id == model_id:
                version.is_active = False
                self._save_registry()
                logger.info(f"Deactivated model: {version.name} v{version.version}")
                return version
        
        raise ValueError(f"Model not found: {model_id}")
    
    def get_active(self) -> Optional[ModelVersion]:
        """Get the currently active model version."""
        for version in self.versions:
            if version.is_active:
                return version
        return None
    
    def get(self, model_id: str) -> Optional[ModelVersion]:
        """Get a model version by ID."""
        for version in self.versions:
            if version.id == model_id:
                return version
        return None
    
    def list_all(self) -> List[ModelVersion]:
        """List all model versions."""
        return sorted(self.versions, key=lambda v: v.created_at, reverse=True)
    
    def delete(self, model_id: str) -> bool:
        """Delete a model version."""
        for i, version in enumerate(self.versions):
            if version.id == model_id:
                # Delete model file
                if version.file_path and Path(version.file_path).exists():
                    Path(version.file_path).unlink()
                
                # Remove from registry
                del self.versions[i]
                self._save_registry()
                
                logger.info(f"Deleted model: {version.name} v{version.version}")
                return True
        
        return False
    
    def update_metrics(self, model_id: str, metrics: ModelMetrics) -> ModelVersion:
        """Update metrics for a model version."""
        for version in self.versions:
            if version.id == model_id:
                version.metrics = metrics
                self._save_registry()
                return version
        
        raise ValueError(f"Model not found: {model_id}")

