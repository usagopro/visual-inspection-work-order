
import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from src.image_generation.schemas import (
    ImageGenerationRequest,
    ImageGenerationResult
)
from src.image_generation.image_client import ImageGenerationClient
from src.image_generation.prompts.generation_prompt import (
    GENERATION_PROMPT
)


class ImageGenerationEngine:

    def __init__(self):
        self.client = ImageGenerationClient()

    @staticmethod
    def _build_visual_context(
        vision_report: dict[str, Any] | None
    ) -> str:

        if not vision_report:
            return "No visual inspection report provided."

        # Vision client returns its analysis under the "analysis" key.
        analysis = vision_report.get("analysis", vision_report)

        relevant_fields = [
            "component_description",
            "physical_observations",
            "physical_abnormalities",
            "configuration_concerns",
            "image_quality",
            "uncertainty_and_limitations",
            "recommended_verification"
        ]

        context_parts = []

        for field in relevant_fields:
            value = analysis.get(field)

            if value is None or value == "" or value == []:
                continue

            if isinstance(value, (dict, list)):
                value = json.dumps(value, indent=2)

            context_parts.append(
                f"{field.replace('_', ' ').title()}: {value}"
            )

        if not context_parts:
            return "No relevant visual observations available."

        return "\n".join(context_parts)

    def generate(
        self,
        request: ImageGenerationRequest | dict[str, Any],
        output_path: str | Path,
        vision_report: dict[str, Any] | None = None
    ) -> dict:

        try:
            validated_request = (
                request
                if isinstance(request, ImageGenerationRequest)
                else ImageGenerationRequest.model_validate(request)
            )
        except ValidationError as error:
            return {
                "success": False,
                "error": f"Invalid generation request: {error}"
            }

        visual_context = self._build_visual_context(vision_report)

        additional_context = validated_request.additional_context

        if additional_context:
            additional_context += "\n\n"

        additional_context += (
            "VISUAL CONTEXT FROM ORIGINAL INSPECTION:\n"
            + visual_context
        )

        prompt = GENERATION_PROMPT.format(
            component_type=validated_request.component_type,
            issue_description=validated_request.issue_description,
            illustration_type=validated_request.illustration_type.value,
            additional_context=additional_context,
            safety_notes="; ".join(validated_request.safety_notes)
            or "No additional safety notes provided."
        )

        result = self.client.generate_image(
            prompt=prompt,
            output_path=output_path
        )

        if not result["success"]:
            return {
                "success": False,
                "error": result["error"]
            }

        final_result = ImageGenerationResult(
            success=True,
            image_path=result["image_path"],
            illustration_type=validated_request.illustration_type,
            description=validated_request.issue_description,
            model=result["model"]
        )

        return final_result.model_dump()
