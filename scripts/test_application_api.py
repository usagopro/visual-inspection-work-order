
import sys
from pathlib import Path
from io import BytesIO
from unittest.mock import patch

from PIL import Image
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.application.api.main import app
from src.application.api import routes


def create_test_image():
    buffer = BytesIO()

    image = Image.new("RGB", (256, 256), color="white")
    image.save(buffer, format="PNG")

    buffer.seek(0)
    return buffer


def mock_workflow(
    image_path,
    complaint,
    output_dir,
    generate_illustration
):
    return {
        "success": True,
        "vision_analysis": {
            "component_type": "Industrial cable"
        },
        "maintenance_work_order": {
            "assessment_summary": "Possible jacket damage.",
            "priority": "medium"
        },
        "generated_illustration": None,
        "human_review_required": True
    }


def main():

    client = TestClient(app)

    # Test 1: Health endpoint
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

    print("API health endpoint: PASSED")

    # Test 2: Valid image submission
    with patch.object(
        routes,
        "_run_ai_workflow",
        side_effect=mock_workflow
    ) as mock_run:

        response = client.post(
            "/api/v1/inspections",
            files={
                "image": (
                    "test.png",
                    create_test_image(),
                    "image/png"
                )
            },
            data={
                "complaint": "Possible damage to cable jacket.",
                "generate_illustration": "false"
            }
        )

        assert response.status_code == 200

        result = response.json()

        assert result["success"] is True
        assert result["status"] == "completed"
        assert result["human_review_required"] is True
        assert result["vision_analysis"] is not None

        mock_run.assert_called_once()

        print("Valid image submission: PASSED")
        print("Workflow invocation: PASSED")
        print("API response structure: PASSED")

    # Test 3: Empty complaint
    response = client.post(
        "/api/v1/inspections",
        files={
            "image": (
                "test.png",
                create_test_image(),
                "image/png"
            )
        },
        data={"complaint": ""}
    )

    assert response.status_code == 422

    print("Empty complaint validation: PASSED")

    # Test 4: Unsupported image
    response = client.post(
        "/api/v1/inspections",
        files={
            "image": (
                "test.txt",
                b"This is not an image.",
                "text/plain"
            )
        },
        data={"complaint": "Inspect this component."}
    )

    assert response.status_code == 400

    print("Invalid image rejection: PASSED")

    print("\nAll application API tests passed!")


if __name__ == "__main__":
    main()
