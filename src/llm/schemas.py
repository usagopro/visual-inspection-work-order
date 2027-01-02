
from enum import Enum

from pydantic import BaseModel, Field


class MaintenancePriority(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class EvidenceAssessment(BaseModel):
    source: str = Field(
        description="Source of evidence: visual inspection or operator complaint."
    )
    evidence: str = Field(
        description="Specific information supporting the assessment."
    )


class MaintenanceIssue(BaseModel):
    issue: str = Field(
        description="Potential maintenance issue identified."
    )
    supporting_evidence: list[EvidenceAssessment]
    uncertainty: str = Field(
        description="What remains unconfirmed about this issue."
    )


class MaintenanceAction(BaseModel):
    action: str = Field(
        description="Recommended maintenance or inspection action."
    )
    purpose: str = Field(
        description="Why this action is recommended."
    )


class MaintenanceWorkOrder(BaseModel):
    component_type: str
    component_description: str

    operator_complaint: str

    assessment_summary: str = Field(
        description="Combined assessment of visual and operator evidence."
    )

    evidence_reconciliation: str = Field(
        description="Explain where visual and complaint evidence agree, differ, or are insufficient."
    )

    potential_maintenance_issues: list[MaintenanceIssue]

    priority: MaintenancePriority

    priority_justification: str

    recommended_actions: list[MaintenanceAction]

    required_verification: list[str]

    required_expertise: list[str]

    safety_precautions: list[str]

    unresolved_questions: list[str]

    limitations: list[str]

    human_review_required: bool = True
