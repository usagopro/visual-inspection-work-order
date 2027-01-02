
from typing import Any

from pydantic import BaseModel, Field


class InspectionResponse(BaseModel):
    success: bool
    inspection_id: str
    status: str

    vision_analysis: dict[str, Any] | None = None
    maintenance_work_order: dict[str, Any] | None = None
    generated_illustration: dict[str, Any] | None = None

    human_review_required: bool = True
    error: str | None = None


class HealthResponse(BaseModel):
    status: str = "healthy"
    application: str = "Visual Inspection and Maintenance Work-Order Generator"
    version: str = "1.0.0"


class InspectionSubmissionResponse(BaseModel):
    success: bool
    inspection_id: str
    status: str
    message: str
    human_review_required: bool = True
