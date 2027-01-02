
import os
import base64
from io import BytesIO
from pathlib import Path

import requests
from dotenv import load_dotenv
from PIL import Image

load_dotenv()


class ImageGenerationClient:

    def __init__(self):
        self.account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        self.api_token = os.getenv("CLOUDFLARE_API_TOKEN")

        self.model = os.getenv(
            "CLOUDFLARE_IMAGE_MODEL",
            "@cf/black-forest-labs/flux-1-schnell"
        )

        if not self.account_id or not self.api_token:
            raise ValueError(
                "Cloudflare Account ID or API token is missing."
            )

        self.url = (
            "https://api.cloudflare.com/client/v4/accounts/"
            f"{self.account_id}/ai/run/{self.model}"
        )

        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }

    def generate_image(
        self,
        prompt: str,
        output_path: str | Path
    ) -> dict:

        if not prompt or not prompt.strip():
            return {
                "success": False,
                "error": "Image generation prompt cannot be empty."
            }

        try:
            response = requests.post(
                self.url,
                headers=self.headers,
                json={"prompt": prompt},
                timeout=180
            )

            if not response.ok:
                raise RuntimeError(
                    f"Cloudflare API error ({response.status_code}): "
                    f"{response.text}"
                )

            data = response.json()

            if not data.get("success"):
                return {
                    "success": False,
                    "error": str(data.get("errors", data))
                }

            image_base64 = data.get("result", {}).get("image")

            if not image_base64:
                return {
                    "success": False,
                    "error": "Cloudflare returned no image data."
                }

            image_bytes = base64.b64decode(image_base64)

            output_path = Path(output_path)
            output_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            image = Image.open(BytesIO(image_bytes))
            image.load()

            image.save(output_path, format="PNG")

            return {
                "success": True,
                "model": self.model,
                "image_path": str(output_path),
                "image_size": image.size,
                "format": "PNG"
            }

        except Exception as error:
            return {
                "success": False,
                "error": (
                    f"Image generation failed: "
                    f"{type(error).__name__}: {error}"
                )
            }
