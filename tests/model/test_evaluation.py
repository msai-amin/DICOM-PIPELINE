"""Tests for model evaluation functionality."""

import numpy as np
import pytest

from mlops.evaluation import EvaluationEngine, EvaluationResult
from mlops.model_registry import ModelRegistry, ModelMetrics


class TestEvaluationEngine:
    """Tests for EvaluationEngine class."""

    def test_init(self, evaluation_engine: EvaluationEngine):
        """Test EvaluationEngine initialization."""
        assert evaluation_engine is not None

    def test_calculate_dice_perfect(self, evaluation_engine: EvaluationEngine):
        """Test Dice coefficient for perfect match."""
        prediction = np.ones((100, 100), dtype=bool)
        ground_truth = np.ones((100, 100), dtype=bool)
        
        dice = evaluation_engine.calculate_dice(prediction, ground_truth)
        
        assert dice == pytest.approx(1.0, rel=0.01)

    def test_calculate_dice_no_overlap(self, evaluation_engine: EvaluationEngine):
        """Test Dice coefficient for no overlap."""
        prediction = np.zeros((100, 100), dtype=bool)
        prediction[:50, :] = True
        
        ground_truth = np.zeros((100, 100), dtype=bool)
        ground_truth[50:, :] = True
        
        dice = evaluation_engine.calculate_dice(prediction, ground_truth)
        
        assert dice == pytest.approx(0.0, abs=0.01)

    def test_calculate_dice_partial_overlap(self, evaluation_engine: EvaluationEngine):
        """Test Dice coefficient for partial overlap."""
        prediction = np.zeros((100, 100), dtype=bool)
        prediction[:60, :] = True
        
        ground_truth = np.zeros((100, 100), dtype=bool)
        ground_truth[40:, :] = True
        
        dice = evaluation_engine.calculate_dice(prediction, ground_truth)
        
        # Should be between 0 and 1
        assert 0 < dice < 1

    def test_calculate_dice_both_empty(self, evaluation_engine: EvaluationEngine):
        """Test Dice coefficient when both masks are empty."""
        prediction = np.zeros((100, 100), dtype=bool)
        ground_truth = np.zeros((100, 100), dtype=bool)
        
        dice = evaluation_engine.calculate_dice(prediction, ground_truth)
        
        assert dice == 1.0  # Convention: empty masks are perfect match

    def test_calculate_iou_perfect(self, evaluation_engine: EvaluationEngine):
        """Test IoU for perfect match."""
        prediction = np.ones((100, 100), dtype=bool)
        ground_truth = np.ones((100, 100), dtype=bool)
        
        iou = evaluation_engine.calculate_iou(prediction, ground_truth)
        
        assert iou == pytest.approx(1.0, rel=0.01)

    def test_calculate_iou_no_overlap(self, evaluation_engine: EvaluationEngine):
        """Test IoU for no overlap."""
        prediction = np.zeros((100, 100), dtype=bool)
        prediction[:50, :] = True
        
        ground_truth = np.zeros((100, 100), dtype=bool)
        ground_truth[50:, :] = True
        
        iou = evaluation_engine.calculate_iou(prediction, ground_truth)
        
        assert iou == pytest.approx(0.0, abs=0.01)

    def test_calculate_accuracy(self, evaluation_engine: EvaluationEngine):
        """Test pixel accuracy calculation."""
        prediction = np.zeros((100, 100), dtype=np.uint8)
        prediction[:50, :] = 1
        
        ground_truth = np.zeros((100, 100), dtype=np.uint8)
        ground_truth[:50, :] = 1
        
        accuracy = evaluation_engine.calculate_accuracy(prediction, ground_truth)
        
        assert accuracy == pytest.approx(1.0, rel=0.01)


class TestEvaluationResult:
    """Tests for EvaluationResult dataclass."""

    def test_evaluation_result_creation(self):
        """Test creating an EvaluationResult."""
        result = EvaluationResult(
            model_id="model-12345678",
            dataset_name="test_dataset",
            dice_score=0.85,
            iou=0.78,
            accuracy=0.95,
            inference_time_ms=150.5,
            samples_evaluated=100,
            failed_samples=2,
            created_at="2024-01-15T10:30:00Z",
        )
        
        assert result.model_id == "model-12345678"
        assert result.dice_score == 0.85
        assert result.samples_evaluated == 100

    def test_evaluation_result_to_dict(self):
        """Test converting EvaluationResult to dictionary."""
        result = EvaluationResult(
            model_id="model-12345678",
            dataset_name="test_dataset",
            dice_score=0.85,
            iou=0.78,
            accuracy=0.95,
            inference_time_ms=150.5,
            samples_evaluated=100,
            failed_samples=2,
            created_at="2024-01-15T10:30:00Z",
        )
        
        data = result.to_dict()
        
        assert isinstance(data, dict)
        assert data["model_id"] == "model-12345678"
        assert data["dice_score"] == 0.85


class TestModelEvaluation:
    """Tests for full model evaluation workflow."""

    def test_evaluate_single_sample(
        self,
        evaluation_engine: EvaluationEngine,
        mock_segmentation_model,
        sample_pixel_array: np.ndarray,
        sample_segmentation_mask: np.ndarray,
    ):
        """Test evaluating a single sample."""
        result = evaluation_engine.evaluate_single(
            mock_segmentation_model,
            sample_pixel_array,
            sample_segmentation_mask,
        )
        
        assert "dice_score" in result
        assert "iou" in result
        assert "accuracy" in result
        assert "inference_time_ms" in result
        assert "confidence" in result

    def test_evaluate_dataset(
        self,
        evaluation_engine: EvaluationEngine,
        mock_segmentation_model,
        sample_evaluation_dataset: list,
    ):
        """Test evaluating a full dataset."""
        result = evaluation_engine.evaluate_dataset(
            mock_segmentation_model,
            sample_evaluation_dataset,
            model_id="test-model-001",
            dataset_name="test_dataset",
        )
        
        assert isinstance(result, EvaluationResult)
        assert result.model_id == "test-model-001"
        assert result.dataset_name == "test_dataset"
        assert result.samples_evaluated == len(sample_evaluation_dataset)

    def test_compare_models(self, evaluation_engine: EvaluationEngine):
        """Test comparing two model evaluation results."""
        result1 = EvaluationResult(
            model_id="model-v1",
            dataset_name="test",
            dice_score=0.80,
            iou=0.75,
            accuracy=0.92,
            inference_time_ms=200.0,
            samples_evaluated=100,
            failed_samples=0,
            created_at="2024-01-01T00:00:00Z",
        )
        
        result2 = EvaluationResult(
            model_id="model-v2",
            dataset_name="test",
            dice_score=0.85,
            iou=0.80,
            accuracy=0.95,
            inference_time_ms=150.0,
            samples_evaluated=100,
            failed_samples=0,
            created_at="2024-01-15T00:00:00Z",
        )
        
        comparison = evaluation_engine.compare_models(result1, result2)
        
        assert comparison["dice_diff"] == pytest.approx(0.05, rel=0.01)
        assert comparison["winner"]["dice"] == "model-v2"
        assert comparison["winner"]["speed"] == "model-v2"


class TestModelRegistry:
    """Tests for model registry functionality."""

    @pytest.fixture
    def temp_registry(self, tmp_path):
        """Create a temporary model registry."""
        return ModelRegistry(storage_path=str(tmp_path / "registry"))

    def test_registry_init(self, temp_registry: ModelRegistry):
        """Test registry initialization."""
        assert temp_registry is not None
        assert temp_registry.storage_path.exists()

    def test_register_model(self, temp_registry: ModelRegistry, tmp_path):
        """Test registering a new model."""
        # Create a dummy model file
        model_file = tmp_path / "model.pt"
        model_file.write_bytes(b"dummy model data")
        
        version = temp_registry.register(
            name="test-segmentation",
            version="1.0.0",
            model_path=str(model_file),
            description="Test model",
        )
        
        assert version.id.startswith("model-")
        assert version.name == "test-segmentation"
        assert version.version == "1.0.0"
        assert not version.is_active

    def test_activate_model(self, temp_registry: ModelRegistry, tmp_path):
        """Test activating a model."""
        model_file = tmp_path / "model.pt"
        model_file.write_bytes(b"dummy model data")
        
        version = temp_registry.register(
            name="test-model",
            version="1.0.0",
            model_path=str(model_file),
        )
        
        activated = temp_registry.activate(version.id)
        
        assert activated.is_active
        
        # Check that get_active returns this model
        active = temp_registry.get_active()
        assert active.id == version.id

    def test_list_models(self, temp_registry: ModelRegistry, tmp_path):
        """Test listing all models."""
        model_file = tmp_path / "model.pt"
        model_file.write_bytes(b"dummy model data")
        
        # Register multiple versions
        temp_registry.register("model", "1.0.0", str(model_file))
        temp_registry.register("model", "1.1.0", str(model_file))
        temp_registry.register("model", "2.0.0", str(model_file))
        
        models = temp_registry.list_all()
        
        assert len(models) == 3

    def test_update_metrics(self, temp_registry: ModelRegistry, tmp_path):
        """Test updating model metrics."""
        model_file = tmp_path / "model.pt"
        model_file.write_bytes(b"dummy model data")
        
        version = temp_registry.register(
            name="test-model",
            version="1.0.0",
            model_path=str(model_file),
        )
        
        metrics = ModelMetrics(
            dice_score=0.85,
            iou=0.78,
            accuracy=0.95,
            inference_time_ms=150.5,
        )
        
        updated = temp_registry.update_metrics(version.id, metrics)
        
        assert updated.metrics.dice_score == 0.85
        assert updated.metrics.iou == 0.78

    def test_delete_model(self, temp_registry: ModelRegistry, tmp_path):
        """Test deleting a model."""
        model_file = tmp_path / "model.pt"
        model_file.write_bytes(b"dummy model data")
        
        version = temp_registry.register(
            name="test-model",
            version="1.0.0",
            model_path=str(model_file),
        )
        
        deleted = temp_registry.delete(version.id)
        
        assert deleted
        assert temp_registry.get(version.id) is None


class TestValidationThresholds:
    """Tests for validation threshold checking."""

    FLEXIBLE_THRESHOLDS = {
        "dice_score": 0.0,
        "iou": 0.0,
        "accuracy": 0.0,
        "max_inference_time_ms": 10000,
    }

    def test_passes_flexible_thresholds(self):
        """Test that any valid result passes flexible thresholds."""
        result = EvaluationResult(
            model_id="test",
            dataset_name="test",
            dice_score=0.5,  # Low but valid
            iou=0.4,
            accuracy=0.7,
            inference_time_ms=500,
            samples_evaluated=10,
            failed_samples=0,
            created_at="2024-01-01T00:00:00Z",
        )
        
        passes = (
            result.dice_score >= self.FLEXIBLE_THRESHOLDS["dice_score"]
            and result.iou >= self.FLEXIBLE_THRESHOLDS["iou"]
            and result.accuracy >= self.FLEXIBLE_THRESHOLDS["accuracy"]
            and result.inference_time_ms <= self.FLEXIBLE_THRESHOLDS["max_inference_time_ms"]
        )
        
        assert passes

    def test_fails_on_timeout(self):
        """Test that extremely slow inference fails threshold."""
        result = EvaluationResult(
            model_id="test",
            dataset_name="test",
            dice_score=0.9,
            iou=0.85,
            accuracy=0.95,
            inference_time_ms=15000,  # Too slow
            samples_evaluated=10,
            failed_samples=0,
            created_at="2024-01-01T00:00:00Z",
        )
        
        passes = result.inference_time_ms <= self.FLEXIBLE_THRESHOLDS["max_inference_time_ms"]
        
        assert not passes

