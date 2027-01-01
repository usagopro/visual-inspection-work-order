
import json
from typing import Any

from pydantic import ValidationError

from src.llm.schemas import MaintenanceWorkOrder
from src.llm.llm_client import LLMClient
from src.llm.prompts.reasoning_prompt import REASONING_PROMPT


class MaintenanceReasoningEngine:
    def __init__(self):
        self.llm_client = LLMClient()

    def generate_work_order(
        self,
        vision_report: dict[str, Any],
        operator_complaint: str
    ) -> dict:

        if not operator_complaint or not operator_complaint.strip():
            return {
                "success": False,
                "error": "Operator complaint cannot be empty."
            }

        if not isinstance(vision_report, dict):
            return {
                "success": False,
                "error": "Vision report must be a dictionary."
            }

        if not vision_report:
            return {
                "success": False,
                "error": "Vision report cannot be empty."
            }

        input_data = {
            "operator_complaint": operator_complaint.strip(),
            "vision_report": vision_report
        }

        complete_prompt = (
            f"{REASONING_PROMPT}\n\n"
            "INPUT DATA:\n"
            f"{json.dumps(input_data, indent=2, ensure_ascii=False)}"
        )

        result = self.llm_client.generate_work_order(complete_prompt)

        if not result["success"]:
            return result

        try:
            work_order = MaintenanceWorkOrder.model_validate(
                result["work_order"]
            )

            return {
                "success": True,
                "model": result["model"],
                "work_order": work_order.model_dump()
            }

        except ValidationError as error:
            return {
                "success": False,
                "error": f"Generated work order validation failed: {error}"
            }
