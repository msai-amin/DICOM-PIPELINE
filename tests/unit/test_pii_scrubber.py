"""Unit tests for PII scrubbing functionality."""

import pytest
from pydicom.dataset import Dataset

from ingestion.pii_scrubber import scrub_pii


class TestPIIScrubber:
    """Tests for PII scrubbing functionality."""

    def test_scrub_patient_name(self, sample_dicom_dataset: Dataset):
        """Test that patient name is scrubbed."""
        original_name = str(sample_dicom_dataset.PatientName)
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert str(scrubbed.PatientName) != original_name
        assert "ANONYMIZED" in str(scrubbed.PatientName) or scrubbed.PatientName == ""

    def test_scrub_patient_id(self, sample_dicom_dataset: Dataset):
        """Test that patient ID is scrubbed."""
        original_id = sample_dicom_dataset.PatientID
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert scrubbed.PatientID != original_id

    def test_scrub_patient_birth_date(self, sample_dicom_dataset: Dataset):
        """Test that patient birth date is scrubbed."""
        assert hasattr(sample_dicom_dataset, "PatientBirthDate")
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        # Birth date should be removed or anonymized
        assert (
            not hasattr(scrubbed, "PatientBirthDate")
            or scrubbed.PatientBirthDate == ""
            or scrubbed.PatientBirthDate != sample_dicom_dataset.PatientBirthDate
        )

    def test_preserve_study_info(self, sample_dicom_dataset: Dataset):
        """Test that study information is preserved."""
        original_modality = sample_dicom_dataset.Modality
        original_rows = sample_dicom_dataset.Rows
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert scrubbed.Modality == original_modality
        assert scrubbed.Rows == original_rows

    def test_preserve_pixel_spacing(self, sample_dicom_dataset: Dataset):
        """Test that pixel spacing is preserved (critical for measurements)."""
        original_spacing = list(sample_dicom_dataset.PixelSpacing)
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert list(scrubbed.PixelSpacing) == original_spacing

    def test_preserve_pixel_data(self, sample_dicom_dataset: Dataset):
        """Test that pixel data is preserved."""
        original_pixel_data = sample_dicom_dataset.PixelData
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert scrubbed.PixelData == original_pixel_data

    def test_original_not_modified(self, sample_dicom_dataset: Dataset):
        """Test that original dataset is not modified."""
        original_name = str(sample_dicom_dataset.PatientName)
        
        _ = scrub_pii(sample_dicom_dataset)
        
        # Original should still have the same name
        assert str(sample_dicom_dataset.PatientName) == original_name

    def test_empty_patient_info(self):
        """Test scrubbing when patient info is empty."""
        ds = Dataset()
        ds.PatientName = ""
        ds.PatientID = ""
        ds.Modality = "DX"
        
        scrubbed = scrub_pii(ds)
        
        assert scrubbed is not None
        assert scrubbed.Modality == "DX"


class TestPIITags:
    """Tests for specific PII tag handling."""

    def test_remove_referring_physician(self, sample_dicom_dataset: Dataset):
        """Test removal of referring physician."""
        sample_dicom_dataset.ReferringPhysicianName = "Dr. Smith"
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert (
            not hasattr(scrubbed, "ReferringPhysicianName")
            or scrubbed.ReferringPhysicianName == ""
        )

    def test_remove_institution_name(self, sample_dicom_dataset: Dataset):
        """Test removal of institution name."""
        sample_dicom_dataset.InstitutionName = "Test Hospital"
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert (
            not hasattr(scrubbed, "InstitutionName")
            or scrubbed.InstitutionName == ""
        )

    def test_remove_station_name(self, sample_dicom_dataset: Dataset):
        """Test removal of station name."""
        sample_dicom_dataset.StationName = "WORKSTATION-01"
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        assert (
            not hasattr(scrubbed, "StationName")
            or scrubbed.StationName == ""
        )

    def test_preserve_uids(self, sample_dicom_dataset: Dataset):
        """Test that UIDs can be preserved or regenerated consistently."""
        original_study_uid = sample_dicom_dataset.StudyInstanceUID
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        # UIDs should exist (may be same or regenerated)
        assert hasattr(scrubbed, "StudyInstanceUID")
        assert scrubbed.StudyInstanceUID != ""


class TestPrivateTags:
    """Tests for private tag handling."""

    def test_remove_private_tags(self, sample_dicom_dataset: Dataset):
        """Test that private tags are removed."""
        # Add a private tag
        sample_dicom_dataset.add_new((0x0011, 0x0010), "LO", "Private Creator")
        sample_dicom_dataset.add_new((0x0011, 0x1001), "LO", "Private Data")
        
        scrubbed = scrub_pii(sample_dicom_dataset)
        
        # Private tags should be removed
        assert (0x0011, 0x0010) not in scrubbed
        assert (0x0011, 0x1001) not in scrubbed


class TestEdgeCases:
    """Edge case tests for PII scrubbing."""

    def test_minimal_dataset(self):
        """Test scrubbing a minimal dataset."""
        ds = Dataset()
        ds.Modality = "DX"
        
        scrubbed = scrub_pii(ds)
        
        assert scrubbed is not None
        assert scrubbed.Modality == "DX"

    def test_unicode_patient_name(self):
        """Test scrubbing unicode patient names."""
        ds = Dataset()
        ds.PatientName = "患者^名前"
        ds.PatientID = "UNICODE-001"
        ds.Modality = "DX"
        
        scrubbed = scrub_pii(ds)
        
        assert "患者" not in str(scrubbed.PatientName)

    def test_multiple_calls_idempotent(self, sample_dicom_dataset: Dataset):
        """Test that multiple scrubbing calls are idempotent."""
        scrubbed1 = scrub_pii(sample_dicom_dataset)
        scrubbed2 = scrub_pii(scrubbed1)
        
        # Second scrub should not change anything significant
        assert str(scrubbed1.PatientName) == str(scrubbed2.PatientName)
        assert scrubbed1.Modality == scrubbed2.Modality

