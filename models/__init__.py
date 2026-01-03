"""Model inference wrappers for segmentation and landmark detection."""

from .base import InferenceWrapper
from .segmentation import SegmentationModel
from .landmark_detection import LandmarkDetectionModel

__all__ = [
    "InferenceWrapper",
    "SegmentationModel",
    "LandmarkDetectionModel",
]

