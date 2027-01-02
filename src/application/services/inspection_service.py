
from pathlib import Path
from typing import Any, Protocol


class VisionAnalyzer(Protocol):

    def analyze_image(self, image_path: str | Path) -> dict[str, Any]:
        ...


class MaintenanceReasoner(Protocol):

    def generate_work_order(
        self,
        vision_report: dict[str, Any],
        operator_complaint: str
    ) -> dict[str, Any]:
        ...


class IllustrationGenerator(Protocol):

    def generate(
        self,
        request: dict[str, Any],
        output_path: str | Path,
        vision_report: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        ...


class InspectionService:

    def __init__(
        self,
        vision_analyzer: VisionAnalyzer,
        reasoning_engine: MaintenanceReasoner,
        image_generation_engine: IllustrationGenerator
    ):
        self.vision_analyzer = vision_analyzer
        self.reasoning_engine = reasoning_engine
        self.image_generation_engine = image_generation_engine

    def process_inspection(
        self,
        image_path: str | Path,
        operator_complaint: str,
        output_dir: str | Path,
        generate_illustration: bool = True
    ) -> dict[str, Any]:

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Step 1: Visual analysis
        vision_result = self.vision_analyzer.analyze_image(image_path)

        if not vision_result.get("success"):
            return {
                "success": False,
                "stage": "vision_analysis",
                "error": vision_result.get("error", "Vision analysis failed.")
            }

        # Step 2: Maintenance reasoning
        work_order_result = self.reasoning_engine.generate_work_order(
            vision_report=vision_result.get("analysis", vision_result),
            operator_complaint=operator_complaint
        )

        if not work_order_result.get("success"):
            return {
                "success": False,
                "stage": "maintenance_reasoning",
                "error": work_order_result.get(
                    "error", "Maintenance reasoning failed."
                ),
                "vision_analysis": vision_result.get("analysis")
            }

        work_order = work_order_result["work_order"]


        illustration_result = None

        if generate_illustration:

            analysis = vision_result.get("analysis", {})

            generation_request = {
                "component_type": analysis.get(
                    "component_type", "Industrial component"
                ),
                "issue_description": work_order.get(
                    "assessment_summary",
                    "General maintenance inspection reference."
                ),
                "illustration_type": "inspection_guide",
                "additional_context": (
                    "Generated from an AI-assisted industrial inspection "
                    "and maintenance assessment."
                ),
                "safety_notes": work_order.get(
                    "safety_precautions", []
                )
            }

            try:
                illustration_result = self.image_generation_engine.generate(
                    request=generation_request,
                    output_path=output_dir / "maintenance_illustration.png",
                    vision_report=vision_result
                )

            except Exception as error:
                illustration_result = {
                    "success": False,
                    "error": (
                        f"Optional illustration generation failed: "
                        f"{type(error).__name__}: {error}"
                    )
                }

        return {
            "success": True,
            "vision_analysis": vision_result.get("analysis"),
            "maintenance_work_order": work_order,
            "generated_illustration": illustration_result,
            "human_review_required": True
        }
