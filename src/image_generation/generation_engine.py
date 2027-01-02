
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
    @staticmethod
    def _build_visual_context(
        vision_report: dict[str, Any] | None
    ) -> str:

        if not vision_report:
            return "No visual inspection report provided."

        analysis = vision_report.get("analysis", vision_report)

        # Prioritize actual observations and abnormalities.
        relevant_fields = [
            "physical_abnormalities",
            "physical_observations",
            "component_description",
            "configuration_concerns",
            "uncertainty_and_limitations",
            "recommended_verification",
            "image_quality"
        ]

        context_parts = []

        for field in relevant_fields:
            value = analysis.get(field)

            if value is None or value == "" or value == []:
                continue

            if isinstance(value, (dict, list)):
                value = json.dumps(value, separators=(",", ":"))

            context_parts.append(
                f"{field.replace('_', ' ').title()}: {value}"
            )

        context = "\n".join(context_parts)

        # Keep visual context within a controlled budget.
        return context[:450]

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

        additional_context = validated_request.additional_context[:150]

        prompt = GENERATION_PROMPT.format(
            component_type=validated_request.component_type[:80],
            issue_description=validated_request.issue_description[:250],
            illustration_type=validated_request.illustration_type.value,
            additional_context=(
                additional_context
                + "\n"
                + visual_context
            ),
            safety_notes="; ".join(
                validated_request.safety_notes
            )[:200] or "No additional safety notes."
        )

        # Enforce the Cloudflare FLUX prompt limit.
        if len(prompt) > 2048:
            return {
                "success": False,
                "error": (
                    "Generated prompt exceeds the "
                    "Cloudflare 2048-character limit."
                )
            }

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
