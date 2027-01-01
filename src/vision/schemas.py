
"""
Structured output schemas for industrial visual inspection.
"""

from pydantic import BaseModel, Field


class PhysicalObservation(BaseModel):
    observation: str = Field(
        description="Directly observable physical characteristic."
    )
    location: str = Field(
        description="Approximate location of the observation."
    )


class InspectionConcern(BaseModel):
    description: str = Field(
        description="Potential physical or configuration concern."
    )
    evidence: str = Field(
        description="Visual evidence supporting the concern."
    )
    location: str = Field(
        description="Approximate location of the concern."
    )
    possible_implications: list[str] = Field(
        description="Potential operational or maintenance implications."
    )


class InspectionReport(BaseModel):
    component_type: str = Field(
        description="Identified industrial component."
    )

    component_description: str = Field(
        description="General visual appearance of the component."
    )

    physical_observations: list[PhysicalObservation]

    physical_abnormalities: list[InspectionConcern]

    configuration_concerns: list[InspectionConcern]

    image_quality: str

    uncertainty_and_limitations: list[str]

    recommended_verification: list[str]
