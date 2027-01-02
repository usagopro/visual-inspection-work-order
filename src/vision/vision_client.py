
"""
Gemini Vision Client for industrial visual inspection.

Responsibilities:
- Validate input images.
- Load and preprocess images.
- Build inspection prompts.
- Call the Gemini vision model.
- Return a standardized result.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.vision.image_validator import validate_image, load_image
from src.vision.prompts.prompt_builder import build_inspection_prompt

import json

from src.vision.schemas import InspectionReport


load_dotenv()


class VisionClient:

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
                timeout=45000
            )
        )

    def analyze_image(self, image_path: str | Path) -> dict:
        """
        Analyze an industrial component image.

        Returns:
            Standardized dictionary containing analysis status,
            model information, observations and image metadata.
        """

        # 1. Validate image
        validation = validate_image(image_path)

        if not validation["valid"]:
            return {
                "success": False,
                "error": validation["error"]
            }

        # 2. Load image
        image = None

        try:
            image = load_image(image_path)

            # 3. Build prompt
            prompt = build_inspection_prompt()

            # 4. Call Gemini

            response = self.client.models.generate_content(
                model=self.model,
                contents=[
                    prompt,
                    image
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=InspectionReport
                )
            )

            # Prefer the SDK's parsed response.
            if response.parsed is not None:

                if isinstance(response.parsed, InspectionReport):
                    report = response.parsed

                else:
                    report = InspectionReport.model_validate(
                        response.parsed
                    )

            # Fall back to parsing the JSON text.
            elif response.text:

                report_data = json.loads(response.text)

                report = InspectionReport.model_validate(
                    report_data
                )

            else:
                return {
                    "success": False,
                    "error": "Gemini returned an empty response."
                }

            # 5. Return standardized result
            return {
                "success": True,
                "model": self.model,
                "analysis": report.model_dump(),
                "image_metadata": validation
            }

        except Exception as error:

            return {
                "success": False,
                "error": (
                    f"Vision analysis failed: "
                    f"{type(error).__name__}: {error}"
                )
            }

        finally:
            if image is not None:
                image.close()
