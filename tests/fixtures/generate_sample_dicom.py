#!/usr/bin/env python3
"""Generate a sample DICOM file for testing.

Run this script to create a sample.dcm file in the fixtures directory.
This file is used by the test suite for unit and integration tests.
"""

import numpy as np
from pathlib import Path

import pydicom
from pydicom.dataset import Dataset, FileDataset
from pydicom.uid import ExplicitVRLittleEndian


def generate_sample_dicom(output_path: Path) -> None:
    """Generate a sample DICOM file with realistic hip imaging data."""
    
    # Create pixel array (320x320 simulated hip X-ray)
    image = np.zeros((320, 320), dtype=np.uint16)
    y, x = np.ogrid[:320, :320]
    
    # Simulate hip anatomy
    # Left femoral head
    left_head = ((x - 100) ** 2 + (y - 160) ** 2) < 40 ** 2
    image[left_head] = 2000
    
    # Right femoral head
    right_head = ((x - 220) ** 2 + (y - 160) ** 2) < 40 ** 2
    image[right_head] = 2000
    
    # Pelvis structure
    pelvis = ((y - 100) < 60) & ((y - 100) > 20) & (x > 80) & (x < 240)
    image[pelvis] = 1500
    
    # Acetabulum regions
    left_acetabulum = ((x - 100) ** 2 + (y - 120) ** 2) < 50 ** 2
    left_acetabulum &= ((x - 100) ** 2 + (y - 120) ** 2) > 35 ** 2
    image[left_acetabulum] = 1800
    
    right_acetabulum = ((x - 220) ** 2 + (y - 120) ** 2) < 50 ** 2
    right_acetabulum &= ((x - 220) ** 2 + (y - 120) ** 2) > 35 ** 2
    image[right_acetabulum] = 1800
    
    # Add realistic noise
    noise = np.random.normal(0, 80, image.shape).astype(np.int16)
    image = np.clip(image.astype(np.int32) + noise, 0, 4095).astype(np.uint16)
    
    # Create file meta
    file_meta = pydicom.Dataset()
    file_meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.1.1"  # Digital X-Ray
    file_meta.MediaStorageSOPInstanceUID = pydicom.uid.generate_uid()
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    file_meta.ImplementationClassUID = pydicom.uid.generate_uid()
    
    # Create dataset
    ds = FileDataset(
        filename_or_obj=str(output_path),
        dataset={},
        file_meta=file_meta,
        preamble=b"\x00" * 128,
    )
    
    # Patient information (anonymized for testing)
    ds.PatientName = "Test^Patient^Sample"
    ds.PatientID = "TEST-SAMPLE-001"
    ds.PatientBirthDate = "19850315"
    ds.PatientSex = "M"
    ds.PatientAge = "039Y"
    
    # Study information
    ds.StudyInstanceUID = pydicom.uid.generate_uid()
    ds.SeriesInstanceUID = pydicom.uid.generate_uid()
    ds.SOPInstanceUID = file_meta.MediaStorageSOPInstanceUID
    ds.SOPClassUID = file_meta.MediaStorageSOPClassUID
    
    ds.StudyDate = "20240101"
    ds.StudyTime = "120000"
    ds.SeriesDate = "20240101"
    ds.SeriesTime = "120100"
    ds.AccessionNumber = "ACC-2024-001"
    ds.Modality = "DX"  # Digital Radiography
    ds.Manufacturer = "DICOM Pipeline Test"
    ds.InstitutionName = "Test Hospital"
    ds.StationName = "TEST-STATION-01"
    ds.StudyDescription = "Hip X-Ray for Pipeline Testing"
    ds.SeriesDescription = "AP Pelvis"
    ds.BodyPartExamined = "PELVIS"
    ds.ViewPosition = "AP"
    
    # Image information
    ds.Rows = 320
    ds.Columns = 320
    ds.BitsAllocated = 16
    ds.BitsStored = 12
    ds.HighBit = 11
    ds.PixelRepresentation = 0
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    
    # Critical pixel spacing for geometry calculations
    ds.ImagerPixelSpacing = [0.5, 0.5]  # 0.5mm x 0.5mm
    ds.PixelSpacing = [0.5, 0.5]
    
    # Distance and magnification
    ds.DistanceSourceToDetector = 1000.0  # mm
    ds.DistanceSourceToPatient = 900.0  # mm
    
    # Window settings
    ds.WindowCenter = 2000
    ds.WindowWidth = 4000
    
    # Pixel data
    ds.PixelData = image.tobytes()
    
    # Save
    ds.save_as(str(output_path))
    print(f"Generated sample DICOM: {output_path}")
    print(f"  Size: {ds.Rows} x {ds.Columns}")
    print(f"  Pixel Spacing: {ds.PixelSpacing}")


if __name__ == "__main__":
    output_dir = Path(__file__).parent
    output_file = output_dir / "sample.dcm"
    generate_sample_dicom(output_file)

