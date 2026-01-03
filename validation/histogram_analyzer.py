"""Histogram analysis for image quality assessment."""

import logging
from typing import Dict, Any

import numpy as np

logger = logging.getLogger(__name__)


def analyze_histogram(pixel_array: np.ndarray) -> Dict[str, Any]:
    """
    Compute histogram statistics for image quality assessment.
    
    Args:
        pixel_array: Image pixel array as numpy array
        
    Returns:
        Dict containing histogram statistics:
        - mean: Mean pixel value
        - std: Standard deviation
        - min: Minimum pixel value
        - max: Maximum pixel value
        - median: Median pixel value
        - entropy: Image entropy (measure of information content)
        - variance: Pixel value variance
    """
    logger.debug("Analyzing image histogram")
    
    # Flatten array for statistics
    flat_array = pixel_array.flatten().astype(np.float64)
    
    # Basic statistics
    mean = float(np.mean(flat_array))
    std = float(np.std(flat_array))
    min_val = float(np.min(flat_array))
    max_val = float(np.max(flat_array))
    median = float(np.median(flat_array))
    variance = float(np.var(flat_array))
    
    # Calculate entropy
    # Normalize to 0-255 range for histogram
    normalized = ((flat_array - min_val) / (max_val - min_val + 1e-10) * 255).astype(np.uint8)
    hist, _ = np.histogram(normalized, bins=256, range=(0, 256))
    hist = hist[hist > 0]  # Remove zero bins
    prob = hist / hist.sum()
    entropy = float(-np.sum(prob * np.log2(prob + 1e-10)))
    
    stats_dict = {
        "mean": mean,
        "std": std,
        "min": min_val,
        "max": max_val,
        "median": median,
        "entropy": entropy,
        "variance": variance,
    }
    
    logger.debug(f"Histogram statistics: mean={mean:.2f}, std={std:.2f}, entropy={entropy:.2f}")
    
    return stats_dict


def detect_noise(pixel_array: np.ndarray, threshold: float = 0.1) -> bool:
    """
    Detect excessive noise in image using variance and entropy metrics.
    
    Args:
        pixel_array: Image pixel array as numpy array
        threshold: Noise threshold (0.0-1.0). Higher values are more lenient.
        
    Returns:
        bool: True if image is too noisy, False otherwise
    """
    logger.debug(f"Detecting noise with threshold={threshold}")
    
    stats_dict = analyze_histogram(pixel_array)
    
    # Normalize variance by image range
    value_range = stats_dict["max"] - stats_dict["min"]
    normalized_variance = stats_dict["variance"] / (value_range ** 2 + 1e-10)
    
    # Normalize entropy (max entropy for 256 bins is log2(256) = 8)
    normalized_entropy = stats_dict["entropy"] / 8.0
    
    # Combine metrics: high variance and low entropy suggests noise
    # Low entropy with high variance indicates random noise rather than structured content
    noise_score = normalized_variance * (1.0 - normalized_entropy)
    
    is_noisy = noise_score > threshold
    
    logger.debug(
        f"Noise detection: variance={normalized_variance:.4f}, "
        f"entropy={normalized_entropy:.4f}, noise_score={noise_score:.4f}, "
        f"is_noisy={is_noisy}"
    )
    
    return is_noisy

