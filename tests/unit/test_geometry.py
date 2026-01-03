"""Unit tests for the GeometryEngine module."""

import math
import numpy as np
import pytest

from geometry.angle_calculator import GeometryEngine
from geometry.pixel_converter import pixel_to_mm


class TestPixelToMM:
    """Tests for pixel to millimeter conversion."""

    def test_pixel_to_mm_basic(self):
        """Test basic pixel to mm conversion."""
        # 100 pixels at 0.5mm spacing = 50mm
        result = pixel_to_mm(100.0, pixel_spacing=0.5)
        assert result == pytest.approx(50.0, rel=0.01)

    def test_pixel_to_mm_zero(self):
        """Test conversion with zero pixels."""
        result = pixel_to_mm(0.0, pixel_spacing=0.5)
        assert result == 0.0

    def test_pixel_to_mm_different_spacing(self):
        """Test conversion with different spacing values."""
        result = pixel_to_mm(200.0, pixel_spacing=0.25)
        assert result == pytest.approx(50.0, rel=0.01)

    def test_pixel_to_mm_negative(self):
        """Test conversion with negative pixel value."""
        result = pixel_to_mm(-100.0, pixel_spacing=0.5)
        assert result == pytest.approx(-50.0, rel=0.01)


class TestGeometryEngine:
    """Tests for GeometryEngine class."""

    def test_init(self, geometry_engine: GeometryEngine):
        """Test GeometryEngine initialization."""
        assert geometry_engine is not None
        assert geometry_engine.pixel_spacing == (0.5, 0.5)

    def test_init_custom_spacing(self):
        """Test initialization with custom pixel spacing."""
        engine = GeometryEngine(pixel_spacing=(0.25, 0.35))
        assert engine.pixel_spacing == (0.25, 0.35)

    def test_calculate_distance_mm(self, geometry_engine: GeometryEngine):
        """Test distance calculation in millimeters."""
        point1 = (0, 0)
        point2 = (100, 0)  # 100 pixels horizontal
        
        distance = geometry_engine.calculate_distance_mm(point1, point2)
        # 100 pixels * 0.5mm = 50mm
        assert distance == pytest.approx(50.0, rel=0.01)

    def test_calculate_distance_mm_diagonal(self, geometry_engine: GeometryEngine):
        """Test diagonal distance calculation."""
        point1 = (0, 0)
        point2 = (100, 100)  # Diagonal
        
        distance = geometry_engine.calculate_distance_mm(point1, point2)
        # sqrt(100^2 + 100^2) * 0.5 = sqrt(20000) * 0.5 ≈ 70.71mm
        expected = math.sqrt(2) * 100 * 0.5
        assert distance == pytest.approx(expected, rel=0.01)

    def test_calculate_distance_mm_same_point(self, geometry_engine: GeometryEngine):
        """Test distance between same point is zero."""
        point = (50, 50)
        distance = geometry_engine.calculate_distance_mm(point, point)
        assert distance == 0.0


class TestAngleCalculations:
    """Tests for angle calculation methods."""

    def test_calculate_line_angle_horizontal(self, geometry_engine: GeometryEngine):
        """Test angle of horizontal line."""
        point1 = (0, 100)
        point2 = (100, 100)
        
        angle = geometry_engine.calculate_line_angle(point1, point2)
        assert angle == pytest.approx(0.0, abs=0.1)

    def test_calculate_line_angle_vertical(self, geometry_engine: GeometryEngine):
        """Test angle of vertical line."""
        point1 = (100, 0)
        point2 = (100, 100)
        
        angle = geometry_engine.calculate_line_angle(point1, point2)
        assert abs(angle) == pytest.approx(90.0, abs=0.1)

    def test_calculate_line_angle_45_degrees(self, geometry_engine: GeometryEngine):
        """Test angle of 45-degree line."""
        point1 = (0, 0)
        point2 = (100, 100)
        
        angle = geometry_engine.calculate_line_angle(point1, point2)
        assert angle == pytest.approx(45.0, abs=0.1)

    def test_calculate_line_angle_negative(self, geometry_engine: GeometryEngine):
        """Test negative angle calculation."""
        point1 = (0, 100)
        point2 = (100, 0)
        
        angle = geometry_engine.calculate_line_angle(point1, point2)
        assert angle == pytest.approx(-45.0, abs=0.1)


class TestTransischialAngle:
    """Tests for transischial angle calculation."""

    def test_calculate_transischial_angle(
        self,
        geometry_engine: GeometryEngine,
        sample_landmarks: list,
    ):
        """Test transischial angle calculation with valid landmarks."""
        angle = geometry_engine.calculate_transischial_angle(sample_landmarks)
        
        # Should be a reasonable angle (close to 0 for normal pelvis)
        assert isinstance(angle, float)
        assert -45 <= angle <= 45  # Reasonable range

    def test_calculate_transischial_angle_insufficient_landmarks(
        self,
        geometry_engine: GeometryEngine,
    ):
        """Test transischial angle with insufficient landmarks."""
        landmarks = [
            (100.0, 160.0, 0.95),
            (220.0, 160.0, 0.93),
        ]  # Only 2 landmarks
        
        # Should handle gracefully or return default
        angle = geometry_engine.calculate_transischial_angle(landmarks)
        assert isinstance(angle, float)


class TestAcetabularAngle:
    """Tests for acetabular angle calculation."""

    def test_calculate_acetabular_angle(
        self,
        geometry_engine: GeometryEngine,
        sample_landmarks: list,
    ):
        """Test acetabular angle calculation with valid landmarks."""
        angle = geometry_engine.calculate_acetabular_angle(sample_landmarks)
        
        # Should be a reasonable angle
        assert isinstance(angle, float)
        assert -90 <= angle <= 90  # Reasonable range

    def test_calculate_acetabular_angle_insufficient_landmarks(
        self,
        geometry_engine: GeometryEngine,
    ):
        """Test acetabular angle with insufficient landmarks."""
        landmarks = [(100.0, 160.0, 0.95)]  # Only 1 landmark
        
        # Should handle gracefully or return default
        angle = geometry_engine.calculate_acetabular_angle(landmarks)
        assert isinstance(angle, float)


class TestEdgeCases:
    """Tests for edge cases in geometry calculations."""

    def test_zero_pixel_spacing(self):
        """Test handling of zero pixel spacing."""
        with pytest.raises((ValueError, ZeroDivisionError)):
            GeometryEngine(pixel_spacing=(0.0, 0.0))

    def test_negative_pixel_spacing(self):
        """Test handling of negative pixel spacing."""
        with pytest.raises(ValueError):
            GeometryEngine(pixel_spacing=(-0.5, 0.5))

    def test_very_large_coordinates(self, geometry_engine: GeometryEngine):
        """Test with very large coordinate values."""
        point1 = (0, 0)
        point2 = (10000, 10000)
        
        distance = geometry_engine.calculate_distance_mm(point1, point2)
        assert distance > 0
        assert not math.isnan(distance)
        assert not math.isinf(distance)

    def test_floating_point_coordinates(self, geometry_engine: GeometryEngine):
        """Test with floating point coordinates."""
        point1 = (0.5, 0.5)
        point2 = (100.7, 100.3)
        
        distance = geometry_engine.calculate_distance_mm(point1, point2)
        assert distance > 0
        assert isinstance(distance, float)

