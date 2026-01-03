"""Experiment tracking for ML workflows."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import uuid

logger = logging.getLogger(__name__)


class ExperimentTracker:
    """
    Simple experiment tracker for logging ML experiments.
    
    Tracks:
    - Experiment metadata
    - Hyperparameters
    - Metrics
    - Artifacts
    """
    
    def __init__(self, storage_path: str = "./experiments"):
        """
        Initialize experiment tracker.
        
        Args:
            storage_path: Path to store experiment logs
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.current_experiment: Optional[Dict[str, Any]] = None
        
        logger.info(f"ExperimentTracker initialized at {storage_path}")
    
    def start_experiment(
        self,
        name: str,
        description: str = "",
        tags: Optional[List[str]] = None,
    ) -> str:
        """
        Start a new experiment.
        
        Args:
            name: Experiment name
            description: Optional description
            tags: Optional tags
            
        Returns:
            Experiment ID
        """
        exp_id = f"exp-{uuid.uuid4().hex[:8]}"
        
        self.current_experiment = {
            'id': exp_id,
            'name': name,
            'description': description,
            'tags': tags or [],
            'started_at': datetime.utcnow().isoformat(),
            'ended_at': None,
            'status': 'running',
            'params': {},
            'metrics': {},
            'artifacts': [],
        }
        
        logger.info(f"Started experiment: {name} (id: {exp_id})")
        
        return exp_id
    
    def log_params(self, params: Dict[str, Any]) -> None:
        """Log hyperparameters."""
        if self.current_experiment is None:
            raise ValueError("No active experiment")
        
        self.current_experiment['params'].update(params)
        logger.debug(f"Logged params: {params}")
    
    def log_metric(self, name: str, value: float, step: Optional[int] = None) -> None:
        """Log a metric value."""
        if self.current_experiment is None:
            raise ValueError("No active experiment")
        
        if name not in self.current_experiment['metrics']:
            self.current_experiment['metrics'][name] = []
        
        entry = {
            'value': value,
            'timestamp': datetime.utcnow().isoformat(),
        }
        if step is not None:
            entry['step'] = step
        
        self.current_experiment['metrics'][name].append(entry)
        logger.debug(f"Logged metric: {name}={value}")
    
    def log_artifact(self, name: str, path: str) -> None:
        """Log an artifact (file reference)."""
        if self.current_experiment is None:
            raise ValueError("No active experiment")
        
        self.current_experiment['artifacts'].append({
            'name': name,
            'path': path,
            'logged_at': datetime.utcnow().isoformat(),
        })
        logger.debug(f"Logged artifact: {name} -> {path}")
    
    def end_experiment(self, status: str = 'completed') -> Dict[str, Any]:
        """
        End the current experiment.
        
        Args:
            status: Final status ('completed', 'failed', 'cancelled')
            
        Returns:
            Experiment data
        """
        if self.current_experiment is None:
            raise ValueError("No active experiment")
        
        self.current_experiment['ended_at'] = datetime.utcnow().isoformat()
        self.current_experiment['status'] = status
        
        # Save experiment
        exp_file = self.storage_path / f"{self.current_experiment['id']}.json"
        with open(exp_file, 'w') as f:
            json.dump(self.current_experiment, f, indent=2)
        
        logger.info(f"Ended experiment: {self.current_experiment['name']} ({status})")
        
        result = self.current_experiment
        self.current_experiment = None
        
        return result
    
    def get_experiment(self, exp_id: str) -> Optional[Dict[str, Any]]:
        """Get experiment by ID."""
        exp_file = self.storage_path / f"{exp_id}.json"
        
        if exp_file.exists():
            with open(exp_file, 'r') as f:
                return json.load(f)
        
        return None
    
    def list_experiments(self, limit: int = 50) -> List[Dict[str, Any]]:
        """List recent experiments."""
        experiments = []
        
        for exp_file in sorted(self.storage_path.glob("exp-*.json"), reverse=True)[:limit]:
            with open(exp_file, 'r') as f:
                experiments.append(json.load(f))
        
        return experiments
    
    def get_best_experiment(self, metric: str, maximize: bool = True) -> Optional[Dict[str, Any]]:
        """
        Get the experiment with the best metric value.
        
        Args:
            metric: Metric name
            maximize: True to find max, False to find min
            
        Returns:
            Best experiment or None
        """
        experiments = self.list_experiments()
        
        best = None
        best_value = None
        
        for exp in experiments:
            if metric in exp.get('metrics', {}):
                values = exp['metrics'][metric]
                if values:
                    final_value = values[-1]['value']
                    
                    if best_value is None:
                        best = exp
                        best_value = final_value
                    elif maximize and final_value > best_value:
                        best = exp
                        best_value = final_value
                    elif not maximize and final_value < best_value:
                        best = exp
                        best_value = final_value
        
        return best

