import sys
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.llm.reasoning_engine import MaintenanceReasoningEngine


# Synthetic Vision output for independent LLM testing.
# This is not a real dataset observation.
mock_vision_report = {
    "component_type": "cable",
    "component_description": "Industrial cable",
    "physical_observations": [
        "A visible irregularity is reported in the cable's outer appearance."
    ],
    "physical_abnormalities": [
        "Possible surface damage; the extent and depth are unconfirmed."
    ],
    "configuration_concerns": [],
    "image_quality": "Sufficient for a preliminary visual assessment.",
    "uncertainty_and_limitations": [
        "Internal conductor condition cannot be determined from the image."
    ],
    "recommended_verification": [
        "Physically inspect the suspected surface area.",
        "Verify electrical continuity using appropriate procedures."
    ]
}

operator_complaint = (
    "The cable has been showing intermittent connectivity. "
    "Please inspect it and recommend the necessary maintenance checks."
)


def main():
    engine = MaintenanceReasoningEngine()

    print("Generating maintenance work order using Gemini...")

    result = engine.generate_work_order(
        vision_report=mock_vision_report,
        operator_complaint=operator_complaint
    )

    print("\nRESULT:")
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))

    if result["success"]:
        print("\nLLM reasoning test successful!")
    else:
        print("\nLLM reasoning test failed.")


if __name__ == "__main__":
    main()
