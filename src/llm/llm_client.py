
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.llm.schemas import MaintenanceWorkOrder


load_dotenv()


class LLMClient:

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is not configured."
            )

        self.client = genai.Client(
            api_key=self.api_key,
            http_options=types.HttpOptions(
                retry_options=types.HttpRetryOptions(
                    attempts=1
                ),
                timeout=60000
            )
        )

    def generate_work_order(
        self,
        prompt: str
    ) -> dict:

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=MaintenanceWorkOrder
                )
            )

            if response.parsed is not None:

                if isinstance(
                    response.parsed,
                    MaintenanceWorkOrder
                ):
                    work_order = response.parsed
                else:
                    work_order = (
                        MaintenanceWorkOrder.model_validate(
                            response.parsed
                        )
                    )

            elif response.text:

                work_order = MaintenanceWorkOrder.model_validate(
                    json.loads(response.text)
                )

            else:
                return {
                    "success": False,
                    "error": "Gemini returned an empty response."
                }

            return {
                "success": True,
                "model": self.model,
                "work_order": work_order.model_dump()
            }

        except Exception as error:

            return {
                "success": False,
                "error": (
                    f"LLM generation failed: "
                    f"{type(error).__name__}: {error}"
                )
            }
