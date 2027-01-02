
import sys
from pathlib import Path
from unittest.mock import patch
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.image_generation.generation_engine import ImageGenerationEngine
from src.image_generation.schemas import (
    ImageGenerationRequest,
    IllustrationType
)


def main():
    engine = ImageGenerationEngine()

    request = ImageGenerationRequest(
        component_type="Industrial cable",
        issue_description="Illustrate possible outer jacket damage.",
        illustration_type=IllustrationType.COMPONENT_DAMAGE,
        safety_notes=["Inspection by qualified personnel."]
    )

    vision_report = {
        "success": True,
        "analysis": {
            "component_description": "Flexible industrial cable.",
            "physical_observations": [
                "Outer jacket appears damaged near one section."
            ],
            "physical_abnormalities": [
                "Possible localized jacket deformation."
            ],
            "configuration_concerns": [],
            "image_quality": "Good visibility.",
            "uncertainty_and_limitations": [
                "Internal conductor condition cannot be determined."
            ],
            "recommended_verification": [
                "Inspect the affected section closely."
            ]
        }
    }

    with tempfile.TemporaryDirectory() as temp_dir:

        mock_result = {
            "success": True,
            "model": "mock-image-model",
            "image_path": str(
                Path(temp_dir) / "test_illustration.png"
            ),
            "image_size": (1024, 1024),
            "format": "PNG"
        }

        with patch.object(
            engine.client,
            "generate_image",
            return_value=mock_result
        ) as mock_generate:

            # Test 1: Generation with Vision report
            result = engine.generate(
                request,
                mock_result["image_path"],
                vision_report=vision_report
            )

            assert result["success"] is True

            generated_prompt = (
                mock_generate.call_args.kwargs["prompt"]
            )

            assert "Flexible industrial cable" in generated_prompt
            assert "Outer jacket appears damaged" in generated_prompt
            assert "Internal conductor condition cannot be determined" in generated_prompt
            assert "Good visibility" in generated_prompt

            print("Vision context integration: PASSED")
            print("Visual observations: PASSED")
            print("Uncertainty preservation: PASSED")
            print("Image quality context: PASSED")

            # Test 2: Generation without Vision report
            mock_generate.reset_mock()

            result_without_vision = engine.generate(
                request,
                mock_result["image_path"]
            )

            assert result_without_vision["success"] is True

            prompt_without_vision = (
                mock_generate.call_args.kwargs["prompt"]
            )

            assert "No visual inspection report provided." in prompt_without_vision

            print("Generation without Vision report: PASSED")

            # Result metadata
            assert result["is_ai_generated"] is True
            assert result["is_actual_inspection_evidence"] is False
            assert result["illustration_type"] == "component_damage"

            print("Result metadata: PASSED")
            print("AI-generated evidence distinction: PASSED")


if __name__ == "__main__":
    main()
