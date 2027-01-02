
from pydantic import BaseModel, Field
from enum import Enum


class IllustrationType(str, Enum):
    COMPONENT_DAMAGE = "component_damage"
    INSPECTION_GUIDE = "inspection_guide"
    MAINTENANCE_PROCEDURE = "maintenance_procedure"


class ImageGenerationRequest(BaseModel):
    component_type: str
    issue_description: str
    illustration_type: IllustrationType
    additional_context: str = ""
    safety_notes: list[str] = Field(default_factory=list)


class ImageGenerationResult(BaseModel):
    success: bool
    image_path: str | None = None
    illustration_type: IllustrationType
    description: str
    model: str | None = None
    error: str | None = None

    # Generated illustrations are references, never inspection evidence.
    is_ai_generated: bool = True
    is_actual_inspection_evidence: bool = False
