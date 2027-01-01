
from pathlib import Path
from typing import Any, Protocol


class VisionAnalyzer(Protocol):
    """
    Interface contract for industrial image analysis.

    Any vision implementation must provide this method.
    """

    def analyze_image(
        self,
        image_path: str | Path
    ) -> dict[str, Any]:
        """
        Analyse an industrial image.

        Returns:
            On success:
                {
                    "success": True,
                    "model": str,
                    "analysis": dict,
                    "image_metadata": dict
                }

            On failure:
                {
                    "success": False,
                    "error": str
                }
        """
        ...
