"""Base inference wrapper interface."""

import logging
import os
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class InferenceWrapper(ABC):
    """Abstract base class for model inference wrappers."""
    
    def __init__(self, mock_mode: bool = None):
        """
        Initialize inference wrapper.
        
        Args:
            mock_mode: If True, use mock inference. If None, check MOCK_MODE env var.
        """
        if mock_mode is None:
            mock_mode = os.getenv("MOCK_MODE", "false").lower() == "true"
        
        self.mock_mode = mock_mode
        logger.info(f"{self.__class__.__name__} initialized with mock_mode={self.mock_mode}")
    
    @abstractmethod
    def predict(self, *args: Any, **kwargs: Any) -> Any:
        """
        Run model inference.
        
        Args:
            *args: Variable length argument list
            **kwargs: Arbitrary keyword arguments
            
        Returns:
            Model prediction results
        """
        pass

