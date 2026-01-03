"""Geometry engine for surgical angle calculations."""

import logging
from typing import List, Tuple

import numpy as np

from .pixel_converter import pixel_to_mm, euclidean_distance_pixels

logger = logging.getLogger(__name__)


class GeometryEngine:
    """Geometry engine for calculating surgical measurements and angles."""
    
    def __init__(self, pixel_spacing: Tuple[float, float]):
        """
        Initialize geometry engine.
        
        Args:
            pixel_spacing: Tuple of (row_spacing, column_spacing) in mm
        """
        self.pixel_spacing = pixel_spacing
        logger.info(f"GeometryEngine initialized with pixel spacing: {pixel_spacing}")
    
    def calculate_line_angle(
        self, point1: Tuple[float, float], point2: Tuple[float, float], point3: Tuple[float, float]
    ) -> float:
        """
        Calculate the angle between two lines formed by three points.
        
        Line 1: point1 -> point2
        Line 2: point2 -> point3
        Angle is measured at point2.
        
        Args:
            point1: First point (x, y)
            point2: Vertex point (x, y) where angle is measured
            point3: Third point (x, y)
            
        Returns:
            Angle in degrees (0-180)
        """
        logger.debug(f"Calculating angle at point2={point2} between point1={point1} and point3={point3}")
        
        # Convert to numpy arrays for easier calculation
        p1 = np.array(point1)
        p2 = np.array(point2)
        p3 = np.array(point3)
        
        # Vectors from point2
        v1 = p1 - p2  # Vector from point2 to point1
        v2 = p3 - p2  # Vector from point2 to point3
        
        # Calculate angle using dot product
        # cos(angle) = (v1 · v2) / (|v1| * |v2|)
        dot_product = np.dot(v1, v2)
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)
        
        if norm_v1 == 0 or norm_v2 == 0:
            logger.warning("Zero-length vector detected in angle calculation")
            return 0.0
        
        # Clamp to [-1, 1] to avoid numerical errors
        cos_angle = np.clip(dot_product / (norm_v1 * norm_v2), -1.0, 1.0)
        angle_rad = np.arccos(cos_angle)
        angle_deg = np.degrees(angle_rad)
        
        logger.debug(f"Calculated angle: {angle_deg:.2f} degrees")
        
        return float(angle_deg)
    
    def calculate_transischial_angle(self, landmarks: List[Tuple[float, float, float]]) -> float:
        """
        Calculate the angle relative to the transischial line.
        
        The transischial line connects the left and right ischial tuberosities.
        This function assumes landmarks contain ischial points at indices 4 and 5
        (as per the mock landmark detection output).
        
        Args:
            landmarks: List of (x, y, confidence) tuples
            
        Returns:
            Angle in degrees
        """
        logger.debug("Calculating transischial angle")
        
        if len(landmarks) < 6:
            raise ValueError(f"Insufficient landmarks for transischial angle calculation. Got {len(landmarks)}, need at least 6")
        
        # Extract ischial points (indices 4 and 5 from mock output)
        ischial_left = (landmarks[4][0], landmarks[4][1])
        ischial_right = (landmarks[5][0], landmarks[5][1])
        
        # Calculate transischial line angle (horizontal reference)
        # Angle from horizontal (0 degrees = horizontal line)
        dx = ischial_right[0] - ischial_left[0]
        dy = ischial_right[1] - ischial_left[1]
        
        transischial_angle = np.degrees(np.arctan2(dy, dx))
        
        logger.info(f"Transischial line angle: {transischial_angle:.2f} degrees from horizontal")
        
        return float(transischial_angle)
    
    def calculate_acetabular_angle(self, landmarks: List[Tuple[float, float, float]]) -> float:
        """
        Calculate the acetabular axis angle.
        
        Uses acetabular landmarks (superior and inferior points) to define
        the acetabular axis and calculates its angle relative to vertical.
        
        Args:
            landmarks: List of (x, y, confidence) tuples
            
        Returns:
            Acetabular angle in degrees (relative to vertical)
        """
        logger.debug("Calculating acetabular angle")
        
        if len(landmarks) < 2:
            raise ValueError(f"Insufficient landmarks for acetabular angle calculation. Got {len(landmarks)}, need at least 2")
        
        # Extract acetabular superior and inferior points (indices 0 and 1 from mock output)
        acetabular_superior = (landmarks[0][0], landmarks[0][1])
        acetabular_inferior = (landmarks[1][0], landmarks[1][1])
        
        # Calculate acetabular axis vector
        dx = acetabular_inferior[0] - acetabular_superior[0]
        dy = acetabular_inferior[1] - acetabular_superior[1]
        
        # Calculate angle from vertical (90 degrees = vertical line)
        # Vertical is (0, -1) in image coordinates (y increases downward)
        angle_from_vertical = np.degrees(np.arctan2(dx, -dy))
        
        # Normalize to 0-180 range
        if angle_from_vertical < 0:
            angle_from_vertical += 180
        
        logger.info(f"Acetabular axis angle: {angle_from_vertical:.2f} degrees from vertical")
        
        return float(angle_from_vertical)
    
    def calculate_angle_between_lines(
        self,
        line1_point1: Tuple[float, float],
        line1_point2: Tuple[float, float],
        line2_point1: Tuple[float, float],
        line2_point2: Tuple[float, float],
    ) -> float:
        """
        Calculate the angle between two lines.
        
        Args:
            line1_point1: First point of line 1
            line1_point2: Second point of line 1
            line2_point1: First point of line 2
            line2_point2: Second point of line 2
            
        Returns:
            Angle between lines in degrees (0-90)
        """
        logger.debug("Calculating angle between two lines")
        
        # Calculate direction vectors
        v1 = np.array(line1_point2) - np.array(line1_point1)
        v2 = np.array(line2_point2) - np.array(line2_point1)
        
        # Normalize vectors
        norm_v1 = np.linalg.norm(v1)
        norm_v2 = np.linalg.norm(v2)
        
        if norm_v1 == 0 or norm_v2 == 0:
            logger.warning("Zero-length vector detected")
            return 0.0
        
        v1_normalized = v1 / norm_v1
        v2_normalized = v2 / norm_v2
        
        # Calculate angle
        dot_product = np.dot(v1_normalized, v2_normalized)
        cos_angle = np.clip(dot_product, -1.0, 1.0)
        angle_rad = np.arccos(cos_angle)
        angle_deg = np.degrees(angle_rad)
        
        # Return acute angle (0-90 degrees)
        if angle_deg > 90:
            angle_deg = 180 - angle_deg
        
        logger.debug(f"Angle between lines: {angle_deg:.2f} degrees")
        
        return float(angle_deg)
    
    def calculate_distance_mm(
        self, point1: Tuple[float, float], point2: Tuple[float, float]
    ) -> float:
        """
        Calculate distance between two points in millimeters.
        
        Args:
            point1: First point (x, y) in pixels
            point2: Second point (x, y) in pixels
            
        Returns:
            Distance in millimeters
        """
        from .pixel_converter import euclidean_distance_mm
        
        return euclidean_distance_mm(point1, point2, self.pixel_spacing)

