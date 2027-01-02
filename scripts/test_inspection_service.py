
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.application.services.inspection_service import InspectionService


class MockVisionAnalyzer:

    def __init__(self, should_fail=False):
        self.should_fail = should_fail

    def analyze_image(self, image_path):
        if self.should_fail:
            return {
                "success": False,
                "error": "Mock vision failure"
            }

        return {
            "success": True,
            "model": "mock-vision",
            "analysis": {
                "component_type": "Industrial cable",
                "component_description": "Flexible industrial cable",
                "physical_observations": [
                    "Possible outer jacket damage"
                ],
                "uncertainty_and_limitations": [
                    "Internal conductor condition is unknown"
                ]
            }
        }


class MockReasoningEngine:

    def __init__(self, should_fail=False):
        self.should_fail = should_fail
        self.received_vision_report = None

    def generate_work_order(
        self,
        vision_report,
        operator_complaint
    ):
        self.received_vision_report = vision_report

        if self.should_fail:
            return {
                "success": False,
                "error": "Mock LLM failure"
            }

        return {
            "success": True,
            "work_order": {
                "assessment_summary": "Possible cable jacket damage.",
                "priority": "medium",
                "safety_precautions": [
                    "Inspection by qualified personnel."
                ]
            }
        }


class MockImageGenerationEngine:

    def __init__(self, should_fail=False, should_raise=False):
        self.should_fail = should_fail
        self.should_raise = should_raise
        self.received_vision_report = None
        self.received_request = None
        self.call_count = 0

    def generate(
        self,
        request,
        output_path,
        vision_report=None
    ):
        self.call_count += 1
        self.received_request = request
        self.received_vision_report = vision_report

        if self.should_raise:
            raise RuntimeError("Mock Cloudflare failure")

        if self.should_fail:
            return {
                "success": False,
                "error": "Mock illustration failure"
            }

        return {
            "success": True,
            "image_path": str(output_path),
            "model": "mock-image-model",
            "is_ai_generated": True,
            "is_actual_inspection_evidence": False
        }


def build_service(
    vision_fail=False,
    llm_fail=False,
    image_fail=False,
    image_raise=False
):
    vision = MockVisionAnalyzer(vision_fail)
    reasoning = MockReasoningEngine(llm_fail)
    image = MockImageGenerationEngine(image_fail, image_raise)

    service = InspectionService(
        vision_analyzer=vision,
        reasoning_engine=reasoning,
        image_generation_engine=image
    )

    return service, vision, reasoning, image


def main():

    with TemporaryDirectory() as temp_dir:

        image_path = Path(temp_dir) / "input.png"
        image_path.touch()

        complaint = "Operator reports possible cable jacket damage."

        # Test 1: Complete successful workflow
        service, vision, reasoning, image = build_service()

        result = service.process_inspection(
            image_path,
            complaint,
            Path(temp_dir) / "success"
        )

        assert result["success"] is True
        assert result["vision_analysis"] is not None
        assert result["maintenance_work_order"] is not None
        assert result["generated_illustration"]["success"] is True

        assert reasoning.received_vision_report["component_type"] == (
            "Industrial cable"
        )

        assert image.received_vision_report["analysis"]["component_type"] == (
            "Industrial cable"
        )

        assert image.received_request["illustration_type"] == (
            "inspection_guide"
        )

        print("Complete workflow: PASSED")
        print("Vision-to-LLM data transfer: PASSED")
        print("Vision-to-image-generation data transfer: PASSED")

        # Test 2: Vision failure
        service, _, reasoning, image = build_service(vision_fail=True)

        result = service.process_inspection(
            image_path,
            complaint,
            Path(temp_dir) / "vision_failure"
        )

        assert result["success"] is False
        assert result["stage"] == "vision_analysis"
        assert reasoning.received_vision_report is None
        assert image.call_count == 0

        print("Vision failure handling: PASSED")

        # Test 3: LLM failure
        service, _, reasoning, image = build_service(llm_fail=True)

        result = service.process_inspection(
            image_path,
            complaint,
            Path(temp_dir) / "llm_failure"
        )

        assert result["success"] is False
        assert result["stage"] == "maintenance_reasoning"
        assert image.call_count == 0

        print("LLM failure handling: PASSED")

        # Test 4: Illustration returns an error
        service, _, _, image = build_service(image_fail=True)

        result = service.process_inspection(
            image_path,
            complaint,
            Path(temp_dir) / "image_failure"
        )

        assert result["success"] is True
        assert result["maintenance_work_order"] is not None
        assert result["generated_illustration"]["success"] is False

        print("Optional illustration failure handling: PASSED")

        # Test 5: Illustration raises an exception
        service, _, _, image = build_service(image_raise=True)

        result = service.process_inspection(
            image_path,
            complaint,
            Path(temp_dir) / "image_exception"
        )

        assert result["success"] is True
        assert result["generated_illustration"]["success"] is False

        print("Illustration exception handling: PASSED")

        # Test 6: Illustration disabled
        service, _, _, image = build_service()

        result = service.process_inspection(
            image_path,
            complaint,
            Path(temp_dir) / "without_illustration",
            generate_illustration=False
        )

        assert result["success"] is True
        assert result["generated_illustration"] is None
        assert image.call_count == 0

        print("Optional illustration disabled: PASSED")

        print("\nAll inspection orchestration tests passed!")


if __name__ == "__main__":
    main()
