"""DICOM file loading and pixel data extraction."""

import logging
from pathlib import Path
from typing import Dict, Any

import numpy as np
import pydicom
from pydicom.dataset import Dataset

logger = logging.getLogger(__name__)


def load_dicom(path: str) -> Dataset:
    """
    Load a DICOM file from the specified path.
    
    Args:
        path: Path to the DICOM file
        
    Returns:
        pydicom.Dataset: Loaded DICOM dataset
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        pydicom.errors.InvalidDicomError: If the file is not a valid DICOM file
    """
    dicom_path = Path(path)
    
    if not dicom_path.exists():
        logger.error(f"DICOM file not found: {path}")
        raise FileNotFoundError(f"DICOM file not found: {path}")
    
    try:
        logger.info(f"Loading DICOM file: {path}")
        dataset = pydicom.dcmread(str(dicom_path))
        logger.info(f"Successfully loaded DICOM file. SOP Instance UID: {getattr(dataset, 'SOPInstanceUID', 'Unknown')}")
        return dataset
    except pydicom.errors.InvalidDicomError as e:
        logger.error(f"Invalid DICOM file: {path}. Error: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Error loading DICOM file: {path}. Error: {str(e)}")
        raise


def extract_pixel_array(ds: Dataset) -> np.ndarray:
    """
    Extract pixel array from DICOM dataset.
    
    Args:
        ds: pydicom Dataset containing pixel data
        
    Returns:
        np.ndarray: Pixel array as numpy array
        
    Raises:
        AttributeError: If pixel data is not present in the dataset
    """
    try:
        logger.debug("Extracting pixel array from DICOM dataset")
        pixel_array = ds.pixel_array
        
        # Log image dimensions
        logger.info(f"Extracted pixel array with shape: {pixel_array.shape}, dtype: {pixel_array.dtype}")
        
        return pixel_array
    except AttributeError as e:
        logger.error(f"Pixel data not found in DICOM dataset. Error: {str(e)}")
        raise AttributeError(f"Pixel data not found in DICOM dataset: {str(e)}")
    except Exception as e:
        logger.error(f"Error extracting pixel array. Error: {str(e)}")
        raise


def get_metadata(ds: Dataset) -> Dict[str, Any]:
    """
    Extract relevant metadata from DICOM dataset.
    
    Args:
        ds: pydicom Dataset
        
    Returns:
        Dict containing relevant metadata fields
    """
    metadata = {}
    
    # Standard DICOM metadata fields
    metadata_fields = [
        "SOPInstanceUID",
        "StudyInstanceUID",
        "SeriesInstanceUID",
        "Modality",
        "Manufacturer",
        "ManufacturerModelName",
        "PatientAge",
        "PatientSex",
        "StudyDate",
        "StudyTime",
        "SeriesNumber",
        "InstanceNumber",
        "Rows",
        "Columns",
        "BitsAllocated",
        "BitsStored",
        "HighBit",
        "PixelSpacing",
        "ImagerPixelSpacing",
        "SliceThickness",
        "KVP",
        "Exposure",
        "WindowCenter",
        "WindowWidth",
    ]
    
    logger.debug("Extracting metadata from DICOM dataset")
    
    for field in metadata_fields:
        if hasattr(ds, field):
            value = getattr(ds, field)
            # Convert pydicom multi-value elements to lists
            if hasattr(value, '__iter__') and not isinstance(value, (str, bytes)):
                try:
                    metadata[field] = [str(v) for v in value]
                except (TypeError, ValueError):
                    metadata[field] = str(value)
            else:
                metadata[field] = str(value) if value is not None else None
    
    logger.info(f"Extracted {len(metadata)} metadata fields")
    return metadata

