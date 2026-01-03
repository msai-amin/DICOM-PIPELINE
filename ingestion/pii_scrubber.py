"""PII (Personally Identifiable Information) scrubbing for DICOM files."""

import logging
from typing import Set

import pydicom
from pydicom.dataset import Dataset
from pydicom.tag import Tag

logger = logging.getLogger(__name__)

# DICOM tags that contain PII (Patient Identifiers)
PII_TAGS: Set[Tag] = {
    Tag(0x0010, 0x0010),  # PatientName
    Tag(0x0010, 0x0020),  # PatientID
    Tag(0x0010, 0x0021),  # IssuerOfPatientID
    Tag(0x0010, 0x0030),  # PatientBirthDate
    Tag(0x0010, 0x0032),  # PatientBirthTime
    Tag(0x0010, 0x0040),  # PatientSex
    Tag(0x0010, 0x1000),  # OtherPatientIDs
    Tag(0x0010, 0x1001),  # OtherPatientNames
    Tag(0x0010, 0x1005),  # PatientBirthName
    Tag(0x0010, 0x1010),  # PatientAge
    Tag(0x0010, 0x1040),  # PatientAddress
    Tag(0x0010, 0x2150),  # CountryOfResidence
    Tag(0x0010, 0x2152),  # RegionOfResidence
    Tag(0x0010, 0x2154),  # PatientTelephoneNumbers
    Tag(0x0010, 0x2160),  # EthnicGroup
    Tag(0x0010, 0x4000),  # PatientComments
    Tag(0x0008, 0x0050),  # AccessionNumber (can be used to identify patient)
    Tag(0x0008, 0x0090),  # ReferringPhysicianName
    Tag(0x0008, 0x0092),  # ReferringPhysicianAddress
    Tag(0x0008, 0x0094),  # ReferringPhysicianTelephoneNumbers
    Tag(0x0008, 0x1048),  # PhysicianOfRecord
    Tag(0x0008, 0x1049),  # PhysicianOfRecordIdentificationSequence
    Tag(0x0008, 0x1050),  # PerformingPhysicianName
    Tag(0x0008, 0x1052),  # PerformingPhysicianIdentificationSequence
    Tag(0x0008, 0x1060),  # NameOfPhysiciansReadingStudy
    Tag(0x0008, 0x1062),  # PhysicianReadingStudyIdentificationSequence
    Tag(0x0032, 0x1032),  # RequestingPhysician
    Tag(0x0032, 0x1033),  # RequestingService
    Tag(0x0038, 0x0010),  # AdmissionID
    Tag(0x0038, 0x0011),  # IssuerOfAdmissionID
    Tag(0x0038, 0x0060),  # ServiceEpisodeID
    Tag(0x0038, 0x0061),  # IssuerOfServiceEpisodeID
    Tag(0x0038, 0x0062),  # ServiceEpisodeDescription
    Tag(0x0038, 0x0300),  # CurrentPatientLocation
    Tag(0x0038, 0x0400),  # PatientInstitutionResidence
    Tag(0x0040, 0x0006),  # ScheduledPerformingPhysicianName
    Tag(0x0040, 0x0241),  # PerformedStationAETitle
    Tag(0x0040, 0x0242),  # PerformedStationName
    Tag(0x0040, 0x0243),  # PerformedLocation
    Tag(0x0040, 0x4027),  # HumanPerformerName
    Tag(0x0040, 0x4028),  # HumanPerformerOrganization
}


def scrub_pii(ds: Dataset) -> Dataset:
    """
    Remove PII (Personally Identifiable Information) from DICOM dataset.
    
    This function creates a copy of the dataset and removes or anonymizes
    all tags that contain patient identifiers or other PII.
    
    Args:
        ds: pydicom Dataset to scrub
        
    Returns:
        pydicom.Dataset: Anonymized copy of the dataset
    """
    logger.info("Scrubbing PII from DICOM dataset")
    
    # Create a copy to avoid modifying the original
    anonymized_ds = ds.copy()
    
    scrubbed_count = 0
    
    # Remove PII tags
    for tag in PII_TAGS:
        if tag in anonymized_ds:
            del anonymized_ds[tag]
            scrubbed_count += 1
            logger.debug(f"Removed PII tag: {tag}")
    
    # Also scrub any private tags (they may contain PII)
    # Private tags have group number with odd value
    tags_to_remove = []
    for tag in anonymized_ds.keys():
        if tag.group % 2 == 1:  # Private tag
            tags_to_remove.append(tag)
    
    for tag in tags_to_remove:
        del anonymized_ds[tag]
        scrubbed_count += 1
        logger.debug(f"Removed private tag: {tag}")
    
    logger.info(f"Scrubbed {scrubbed_count} PII-related tags from DICOM dataset")
    
    return anonymized_ds

