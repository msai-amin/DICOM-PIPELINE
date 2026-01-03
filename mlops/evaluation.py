"""Evaluation engine for model testing."""

import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class EvaluationResult:
    """Evaluation result for a test run."""
    model_id: str
    dataset_name: str
    dice_score: float
    iou: float
    accuracy: float
    inference_time_ms: float
    samples_evaluated: int
    failed_samples: int
    created_at: str
    detailed_results: Optional[List[Dict[str, Any]]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


class EvaluationEngine:
    """
    Evaluation engine for running model tests.
    
    Calculates:
    - Dice coefficient (segmentation overlap)
    - IoU (Intersection over Union)
    - Pixel accuracy
    - Inference time
    """
    
    def __init__(self):
        logger.info("EvaluationEngine initialized")
    
    def calculate_dice(
        self,
        prediction: np.ndarray,
        ground_truth: np.ndarray,
    ) -> float:
        """
        Calculate Dice coefficient.
        
        Dice = 2 * |A ∩ B| / (|A| + |B|)
        
        Args:
            prediction: Predicted segmentation mask
            ground_truth: Ground truth mask
            
        Returns:
            Dice coefficient (0-1)
        """
        prediction = prediction.astype(bool)
        ground_truth = ground_truth.astype(bool)
        
        intersection = np.logical_and(prediction, ground_truth).sum()
        sum_masks = prediction.sum() + ground_truth.sum()
        
        if sum_masks == 0:
            return 1.0  # Both empty
        
        dice = 2.0 * intersection / sum_masks
        return float(dice)
    
    def calculate_iou(
        self,
        prediction: np.ndarray,
        ground_truth: np.ndarray,
    ) -> float:
        """
        Calculate Intersection over Union (Jaccard Index).
        
        IoU = |A ∩ B| / |A ∪ B|
        
        Args:
            prediction: Predicted segmentation mask
            ground_truth: Ground truth mask
            
        Returns:
            IoU score (0-1)
        """
        prediction = prediction.astype(bool)
        ground_truth = ground_truth.astype(bool)
        
        intersection = np.logical_and(prediction, ground_truth).sum()
        union = np.logical_or(prediction, ground_truth).sum()
        
        if union == 0:
            return 1.0  # Both empty
        
        iou = intersection / union
        return float(iou)
    
    def calculate_accuracy(
        self,
        prediction: np.ndarray,
        ground_truth: np.ndarray,
    ) -> float:
        """
        Calculate pixel-wise accuracy.
        
        Args:
            prediction: Predicted segmentation mask
            ground_truth: Ground truth mask
            
        Returns:
            Accuracy (0-1)
        """
        correct = (prediction == ground_truth).sum()
        total = prediction.size
        
        return float(correct / total)
    
    def evaluate_single(
        self,
        model,
        image: np.ndarray,
        ground_truth: np.ndarray,
    ) -> Dict[str, float]:
        """
        Evaluate model on a single sample.
        
        Args:
            model: Model with predict() method
            image: Input image
            ground_truth: Ground truth segmentation
            
        Returns:
            Dictionary with metrics
        """
        import time
        
        start_time = time.time()
        prediction, confidence = model.predict(image)
        inference_time = (time.time() - start_time) * 1000  # ms
        
        dice = self.calculate_dice(prediction, ground_truth)
        iou = self.calculate_iou(prediction, ground_truth)
        accuracy = self.calculate_accuracy(prediction, ground_truth)
        
        return {
            'dice_score': dice,
            'iou': iou,
            'accuracy': accuracy,
            'inference_time_ms': inference_time,
            'confidence': confidence,
        }
    
    def evaluate_dataset(
        self,
        model,
        dataset: List[Tuple[np.ndarray, np.ndarray]],
        model_id: str,
        dataset_name: str,
        progress_callback=None,
    ) -> EvaluationResult:
        """
        Evaluate model on a dataset.
        
        Args:
            model: Model with predict() method
            dataset: List of (image, ground_truth) tuples
            model_id: ID of the model being evaluated
            dataset_name: Name of the dataset
            progress_callback: Optional callback(progress, total)
            
        Returns:
            EvaluationResult
        """
        logger.info(f"Evaluating model {model_id} on {dataset_name} ({len(dataset)} samples)")
        
        results = []
        failed = 0
        
        for i, (image, ground_truth) in enumerate(dataset):
            try:
                result = self.evaluate_single(model, image, ground_truth)
                results.append(result)
            except Exception as e:
                logger.error(f"Evaluation failed for sample {i}: {e}")
                failed += 1
            
            if progress_callback:
                progress_callback(i + 1, len(dataset))
        
        if not results:
            raise ValueError("All samples failed evaluation")
        
        # Aggregate metrics
        avg_dice = np.mean([r['dice_score'] for r in results])
        avg_iou = np.mean([r['iou'] for r in results])
        avg_accuracy = np.mean([r['accuracy'] for r in results])
        avg_inference = np.mean([r['inference_time_ms'] for r in results])
        
        evaluation_result = EvaluationResult(
            model_id=model_id,
            dataset_name=dataset_name,
            dice_score=float(avg_dice),
            iou=float(avg_iou),
            accuracy=float(avg_accuracy),
            inference_time_ms=float(avg_inference),
            samples_evaluated=len(results),
            failed_samples=failed,
            created_at=datetime.utcnow().isoformat(),
            detailed_results=results,
        )
        
        logger.info(
            f"Evaluation complete: Dice={avg_dice:.4f}, IoU={avg_iou:.4f}, "
            f"Accuracy={avg_accuracy:.4f}, {failed} failed"
        )
        
        return evaluation_result
    
    def compare_models(
        self,
        result1: EvaluationResult,
        result2: EvaluationResult,
    ) -> Dict[str, Any]:
        """
        Compare two evaluation results.
        
        Args:
            result1: First evaluation result
            result2: Second evaluation result
            
        Returns:
            Comparison dictionary
        """
        return {
            'model1_id': result1.model_id,
            'model2_id': result2.model_id,
            'dice_diff': result2.dice_score - result1.dice_score,
            'iou_diff': result2.iou - result1.iou,
            'accuracy_diff': result2.accuracy - result1.accuracy,
            'inference_diff': result2.inference_time_ms - result1.inference_time_ms,
            'winner': {
                'dice': result2.model_id if result2.dice_score > result1.dice_score else result1.model_id,
                'iou': result2.model_id if result2.iou > result1.iou else result1.model_id,
                'accuracy': result2.model_id if result2.accuracy > result1.accuracy else result1.model_id,
                'speed': result2.model_id if result2.inference_time_ms < result1.inference_time_ms else result1.model_id,
            }
        }

