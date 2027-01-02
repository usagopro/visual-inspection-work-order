
import sys
from pathlib import Path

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
        component_type="Industrial electrical cable",
        issue_description=(
            "Illustrate a hypothetical area of outer jacket damage "
            "on an industrial electrical cable. Show the cable cross-section "
            "and distinguish the outer insulation from internal conductors. "
            "Do not imply that internal damage is confirmed."
        ),
        illustration_type=IllustrationType.COMPONENT_DAMAGE,
        additional_context=(
            "Educational maintenance reference illustration."
        ),
        safety_notes=[
            "Electrical equipment must be de-energized before inspection.",
            "Inspection must be performed by qualified personnel."
        ]
    )

    output_path = (
        PROJECT_ROOT
        / "outputs"
        / "generated"
        / "cable_inspection_reference.png"
    )

    print("Generating maintenance illustration...")

    result = engine.generate(request, output_path)

    if result["success"]:
        print("\nImage generation successful!")
        print("Saved to:", result["image_path"])
        print("Model:", result["model"])
        print("AI generated:", result["is_ai_generated"])
    else:
        print("\nImage generation failed:")
        print(result["error"])


if __name__ == "__main__":
    main()
