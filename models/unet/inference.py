"""Inference wrapper for U-Net model."""

import logging
import os
from pathlib import Path
from typing import Tuple, Optional

import numpy as np
import torch

from .model import create_unet, UNet
from ..base import InferenceWrapper

logger = logging.getLogger(__name__)


class UNetInference(InferenceWrapper):
    """U-Net inference wrapper for production use."""
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        device: Optional[str] = None,
        mock_mode: bool = None,
    ):
        """
        Initialize U-Net inference wrapper.
        
        Args:
            model_path: Path to trained model weights
            device: Device to use ('cuda', 'cpu', or None for auto-detection)
            mock_mode: If True, use mock inference
        """
        super().__init__(mock_mode=mock_mode)
        
        if device is None:
            device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.device = torch.device(device)
        
        self.model: Optional[UNet] = None
        self.model_path = model_path
        
        if not self.mock_mode and model_path and Path(model_path).exists():
            self._load_model(model_path)
        elif not self.mock_mode:
            logger.warning("No model path provided or model not found. Falling back to mock mode.")
            self.mock_mode = True
        
        logger.info(f"UNetInference initialized: device={device}, mock_mode={self.mock_mode}")
    
    def _load_model(self, model_path: str) -> None:
        """Load model from file."""
        try:
            self.model = create_unet(n_channels=1, n_classes=2, pretrained_path=model_path)
            self.model.to(self.device)
            self.model.eval()
            logger.info(f"Model loaded from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            self.mock_mode = True
    
    def preprocess(self, image: np.ndarray) -> torch.Tensor:
        """
        Preprocess image for model input.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Preprocessed tensor
        """
        # Normalize to 0-1 range
        if image.max() > 1:
            image = image.astype(np.float32) / image.max()
        
        # Add batch and channel dimensions if needed
        if image.ndim == 2:
            image = image[np.newaxis, np.newaxis, ...]  # (1, 1, H, W)
        elif image.ndim == 3:
            image = image[np.newaxis, ...]  # (1, C, H, W)
        
        tensor = torch.from_numpy(image).float().to(self.device)
        return tensor
    
    def postprocess(self, output: torch.Tensor) -> np.ndarray:
        """
        Postprocess model output.
        
        Args:
            output: Model output tensor
            
        Returns:
            Segmentation mask as numpy array
        """
        # Apply softmax and get class predictions
        probs = torch.softmax(output, dim=1)
        mask = torch.argmax(probs, dim=1)
        
        # Convert to numpy
        mask_np = mask.squeeze().cpu().numpy().astype(np.uint8)
        return mask_np
    
    def predict(self, image: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Run segmentation inference.
        
        Args:
            image: Input image as numpy array
            
        Returns:
            Tuple of (segmentation_mask, confidence)
        """
        logger.debug(f"Running inference on image with shape: {image.shape}")
        
        if self.mock_mode:
            return self._mock_predict(image)
        
        # Preprocess
        input_tensor = self.preprocess(image)
        
        # Run inference
        with torch.no_grad():
            output = self.model(input_tensor)
        
        # Postprocess
        mask = self.postprocess(output)
        
        # Calculate confidence as mean probability of predicted class
        probs = torch.softmax(output, dim=1)
        confidence = probs.max(dim=1).values.mean().item()
        
        logger.info(f"Inference complete. Mask shape: {mask.shape}, confidence: {confidence:.3f}")
        
        return mask, confidence
    
    def _mock_predict(self, image: np.ndarray) -> Tuple[np.ndarray, float]:
        """Generate mock segmentation for testing."""
        from ..segmentation import SegmentationModel
        
        # Use existing mock implementation
        mock_model = SegmentationModel(mock_mode=True)
        return mock_model._mock_predict(image)


class UNetLandmarkDetector(InferenceWrapper):
    """Landmark detection using U-Net segmentation + post-processing."""
    
    def __init__(
        self,
        segmentation_model: Optional[UNetInference] = None,
        mock_mode: bool = None,
    ):
        super().__init__(mock_mode=mock_mode)
        
        if segmentation_model is None:
            segmentation_model = UNetInference(mock_mode=mock_mode)
        
        self.segmentation_model = segmentation_model
    
    def predict(
        self, image: np.ndarray, mask: Optional[np.ndarray] = None
    ) -> list:
        """
        Detect landmarks from image.
        
        If mask is not provided, runs segmentation first.
        
        Args:
            image: Input image
            mask: Optional pre-computed segmentation mask
            
        Returns:
            List of (x, y, confidence) tuples
        """
        if self.mock_mode:
            from ..landmark_detection import LandmarkDetectionModel
            mock_model = LandmarkDetectionModel(mock_mode=True)
            if mask is None:
                mask = np.zeros((image.shape[0], image.shape[1]), dtype=np.uint8)
            return mock_model._mock_predict(image, mask)
        
        # Run segmentation if mask not provided
        if mask is None:
            mask, _ = self.segmentation_model.predict(image)
        
        # Extract landmarks from mask using connected components
        landmarks = self._extract_landmarks(mask)
        
        return landmarks
    
    def _extract_landmarks(self, mask: np.ndarray) -> list:
        """Extract landmark coordinates from segmentation mask."""
        try:
            from scipy import ndimage
            # Find connected components
            labeled, num_features = ndimage.label(mask > 0)
        except ImportError:
            # Fallback: treat entire mask as one component
            labeled = (mask > 0).astype(int)
            num_features = 1 if np.any(mask > 0) else 0
        
        landmarks = []
        for i in range(1, num_features + 1):
            component = labeled == i
            # Find centroid
            coords = np.where(component)
            if len(coords[0]) > 0:
                y_center = coords[0].mean()
                x_center = coords[1].mean()
                # Confidence based on component size
                size = len(coords[0])
                confidence = min(0.5 + (size / 1000), 0.99)
                landmarks.append((float(x_center), float(y_center), float(confidence)))
        
        return landmarks

