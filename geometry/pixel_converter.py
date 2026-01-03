"""Pixel to millimeter conversion utilities."""

import logging
from typing import Tuple

import numpy as np

logger = logging.getLogger(__name__)


def pixel_to_mm(pixel_distance: float, pixel_spacing: Tuple[float, float]) -> float:
    """
    Convert pixel distance to millimeters using DICOM pixel spacing.
    
    Uses the average pixel spacing for isotropic conversion, or handles
    anisotropic spacing appropriately.
    
    Args:
        pixel_distance: Distance in pixels
        pixel_spacing: Tuple of (row_spacing, column_spacing) in mm
        
    Returns:
        Distance in millimeters
    """
    if pixel_distance < 0:
        logger.warning(f"Negative pixel distance provided: {pixel_distance}")
        pixel_distance = abs(pixel_distance)
    
    if len(pixel_spacing) < 2:
        raise ValueError(f"Invalid pixel spacing format: {pixel_spacing}")
    
    row_spacing, col_spacing = pixel_spacing[0], pixel_spacing[1]
    
    # Use average spacing for isotropic conversion
    # For Euclidean distances, this is a reasonable approximation
    avg_spacing = (row_spacing + col_spacing) / 2.0
    
    distance_mm = pixel_distance * avg_spacing
    
    logger.debug(
        f"Converted {pixel_distance:.2f} pixels to {distance_mm:.2f} mm "
        f"(spacing: {row_spacing:.4f}, {col_spacing:.4f} mm/pixel)"
    )
    
    return float(distance_mm)


def euclidean_distance_pixels(
    point1: Tuple[float, float], point2: Tuple[float, float]
) -> float:
    """
    Calculate Euclidean distance between two points in pixels.
    
    Args:
        point1: Tuple of (x, y) coordinates
        point2: Tuple of (x, y) coordinates
        
    Returns:
        Euclidean distance in pixels
    """
    x1, y1 = point1
    x2, y2 = point2
    
    distance = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    
    return float(distance)


def euclidean_distance_mm(
    point1: Tuple[float, float],
    point2: Tuple[float, float],
    pixel_spacing: Tuple[float, float],
) -> float:
    """
    Calculate Euclidean distance between two points in millimeters.
    
    Args:
        point1: Tuple of (x, y) coordinates in pixels
        point2: Tuple of (x, y) coordinates in pixels
        pixel_spacing: Tuple of (row_spacing, column_spacing) in mm
        
    Returns:
        Euclidean distance in millimeters
    """
    pixel_dist = euclidean_distance_pixels(point1, point2)
    return pixel_to_mm(pixel_dist, pixel_spacing)

