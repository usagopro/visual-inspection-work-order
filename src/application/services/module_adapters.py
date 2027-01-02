
from src.application.services.inspection_service import InspectionService


def build_inspection_service() -> InspectionService:
    """
    Instantiate the individual AI modules and connect them
    to the application orchestration service.
    """

    # Imports are deferred because the feature modules are
    # maintained on separate Git branches.
    from src.vision.vision_client import VisionClient
    from src.llm.reasoning_engine import MaintenanceReasoningEngine
    from src.image_generation.generation_engine import ImageGenerationEngine

    vision_client = VisionClient()
    reasoning_engine = MaintenanceReasoningEngine()
    image_generation_engine = ImageGenerationEngine()

    return InspectionService(
        vision_analyzer=vision_client,
        reasoning_engine=reasoning_engine,
        image_generation_engine=image_generation_engine
    )
