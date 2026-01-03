"""3D reconstruction from 2D segmentation masks."""

import logging
from typing import Dict, Any, Optional, Tuple
import numpy as np

logger = logging.getLogger(__name__)


class Reconstruction3D:
    """
    Convert 2D segmentation mask to 3D mesh representation.
    
    This is a simplified implementation for demonstration.
    In production, multiple slices would be stacked and
    marching cubes applied for surface extraction.
    """
    
    def __init__(self):
        logger.info("Reconstruction3D initialized")
    
    def create_mesh_from_mask(
        self,
        mask: np.ndarray,
        pixel_spacing: Tuple[float, float] = (1.0, 1.0),
        slice_thickness: float = 3.0,
    ) -> Dict[str, Any]:
        """
        Create a 3D mesh representation from a 2D segmentation mask.
        
        Args:
            mask: 2D segmentation mask (H, W)
            pixel_spacing: Physical pixel spacing in mm (row, col)
            slice_thickness: Slice thickness in mm
            
        Returns:
            Dictionary containing mesh data (vertices, faces, normals)
        """
        logger.info(f"Creating 3D mesh from mask with shape {mask.shape}")
        
        if mask.ndim != 2:
            raise ValueError(f"Expected 2D mask, got shape {mask.shape}")
        
        # For a single 2D slice, we create an extruded mesh
        height, width = mask.shape
        
        # Find contours of the mask
        vertices, faces = self._extrude_mask(mask, pixel_spacing, slice_thickness)
        
        # Calculate normals
        normals = self._calculate_normals(vertices, faces)
        
        mesh_data = {
            "vertices": vertices.tolist(),
            "faces": faces.tolist(),
            "normals": normals.tolist(),
            "metadata": {
                "source_shape": mask.shape,
                "pixel_spacing": pixel_spacing,
                "slice_thickness": slice_thickness,
                "num_vertices": len(vertices),
                "num_faces": len(faces),
            }
        }
        
        logger.info(f"Mesh created: {len(vertices)} vertices, {len(faces)} faces")
        
        return mesh_data
    
    def _extrude_mask(
        self,
        mask: np.ndarray,
        pixel_spacing: Tuple[float, float],
        thickness: float,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extrude 2D mask into 3D mesh.
        
        Args:
            mask: 2D binary mask
            pixel_spacing: Physical spacing
            thickness: Extrusion depth
            
        Returns:
            Tuple of (vertices, faces)
        """
        # Find boundary pixels
        try:
            from scipy import ndimage
            # Erode mask and find boundary
            eroded = ndimage.binary_erosion(mask > 0)
            boundary = (mask > 0) & ~eroded
        except ImportError:
            # Fallback: use all mask pixels as boundary
            boundary = mask > 0
        
        # Erode mask and find boundary
        eroded = ndimage.binary_erosion(mask > 0)
        boundary = (mask > 0) & ~eroded
        
        # Get boundary coordinates
        coords = np.argwhere(boundary)
        
        if len(coords) == 0:
            # If no boundary, use all mask pixels
            coords = np.argwhere(mask > 0)
        
        if len(coords) == 0:
            # Empty mask
            return np.array([]), np.array([])
        
        # Subsample for performance
        if len(coords) > 500:
            indices = np.linspace(0, len(coords) - 1, 500).astype(int)
            coords = coords[indices]
        
        # Convert to physical coordinates
        row_spacing, col_spacing = pixel_spacing
        
        # Create vertices for top and bottom surfaces
        top_vertices = np.column_stack([
            coords[:, 1] * col_spacing,  # x
            coords[:, 0] * row_spacing,  # y
            np.zeros(len(coords)),        # z (top)
        ])
        
        bottom_vertices = np.column_stack([
            coords[:, 1] * col_spacing,  # x
            coords[:, 0] * row_spacing,  # y
            np.full(len(coords), thickness),  # z (bottom)
        ])
        
        vertices = np.vstack([top_vertices, bottom_vertices])
        
        # Create faces connecting top and bottom
        n = len(coords)
        faces = []
        
        for i in range(n - 1):
            # Side faces
            faces.append([i, i + 1, n + i + 1])
            faces.append([i, n + i + 1, n + i])
        
        # Close the loop
        faces.append([n - 1, 0, n])
        faces.append([n - 1, n, 2 * n - 1])
        
        faces = np.array(faces)
        
        return vertices, faces
    
    def _calculate_normals(
        self,
        vertices: np.ndarray,
        faces: np.ndarray,
    ) -> np.ndarray:
        """Calculate face normals for mesh."""
        if len(faces) == 0:
            return np.array([])
        
        normals = []
        for face in faces:
            v0, v1, v2 = vertices[face]
            edge1 = v1 - v0
            edge2 = v2 - v0
            normal = np.cross(edge1, edge2)
            norm = np.linalg.norm(normal)
            if norm > 0:
                normal = normal / norm
            normals.append(normal)
        
        return np.array(normals)
    
    def export_gltf(
        self,
        mesh_data: Dict[str, Any],
        output_path: str,
    ) -> str:
        """
        Export mesh to GLTF format for Three.js.
        
        Args:
            mesh_data: Mesh data dictionary
            output_path: Output file path
            
        Returns:
            Path to exported file
        """
        # Note: Full GLTF export would require a library like pygltflib
        # This is a placeholder for the export functionality
        
        logger.info(f"Exporting mesh to GLTF: {output_path}")
        
        # For now, export as JSON which Three.js can also load
        import json
        
        with open(output_path, 'w') as f:
            json.dump(mesh_data, f)
        
        return output_path


def create_3d_from_2d(
    mask: np.ndarray,
    pixel_spacing: Tuple[float, float] = (1.0, 1.0),
    slice_thickness: float = 3.0,
) -> Dict[str, Any]:
    """
    Convenience function to create 3D mesh from 2D mask.
    
    Args:
        mask: 2D segmentation mask
        pixel_spacing: Physical pixel spacing
        slice_thickness: Slice thickness
        
    Returns:
        Mesh data dictionary
    """
    renderer = Reconstruction3D()
    return renderer.create_mesh_from_mask(mask, pixel_spacing, slice_thickness)

