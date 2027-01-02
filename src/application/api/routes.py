
import json
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from uuid import UUID, uuid4
from PIL import Image, UnidentifiedImageError

from src.application.api.schemas import (
    HealthResponse,
    InspectionResponse
)

router = APIRouter()

PROJECT_ROOT = Path(__file__).resolve().parents[3]
INSPECTION_DIR = PROJECT_ROOT / "outputs" / "inspections"

MAX_FILE_SIZE = 15 * 1024 * 1024
MIN_DIMENSION = 64
MAX_DIMENSION = 8192

SUPPORTED_FORMATS = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp"
}


@router.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse()


def _run_ai_workflow(
    image_path: Path,
    complaint: str,
    output_dir: Path,
    generate_illustration: bool
):
    from src.application.services.module_adapters import (
        build_inspection_service
    )

    service = build_inspection_service()

    return service.process_inspection(
        image_path=image_path,
        operator_complaint=complaint,
        output_dir=output_dir,
        generate_illustration=generate_illustration
    )


@router.post(
    "/inspections",
    response_model=InspectionResponse
)
async def submit_inspection(
    image: UploadFile = File(...),
    complaint: str = Form(..., min_length=1, max_length=2000),
    generate_illustration: bool = Form(default=True)
):

    image_bytes = await image.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds the 15 MB upload limit."
        )

    try:
        with Image.open(BytesIO(image_bytes)) as uploaded_image:
            image_format = uploaded_image.format
            width, height = uploaded_image.size
            uploaded_image.verify()

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError
    ):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid supported image."
        )

    if image_format not in SUPPORTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG and WEBP images are supported."
        )

    if (
        width < MIN_DIMENSION
        or height < MIN_DIMENSION
        or width > MAX_DIMENSION
        or height > MAX_DIMENSION
    ):
        raise HTTPException(
            status_code=400,
            detail="Image dimensions must be between 64 and 8192 pixels."
        )

    inspection_id = str(uuid4())
    inspection_path = INSPECTION_DIR / inspection_id
    inspection_path.mkdir(parents=True, exist_ok=False)

    image_path = inspection_path / (
        f"input{SUPPORTED_FORMATS[image_format]}"
    )

    image_path.write_bytes(image_bytes)

    submission_data = {
        "inspection_id": inspection_id,
        "status": "processing",
        "complaint": complaint.strip(),
        "image_path": str(image_path),
        "image_format": image_format,
        "image_dimensions": {
            "width": width,
            "height": height
        }
    }

    metadata_path = inspection_path / "submission.json"

    try:
        metadata_path.write_text(
            json.dumps(submission_data, indent=2),
            encoding="utf-8"
        )

        result = await run_in_threadpool(
            _run_ai_workflow,
            image_path,
            complaint.strip(),
            inspection_path,
            generate_illustration
        )

        submission_data["status"] = (
            "completed" if result.get("success") else "failed"
        )

        submission_data["error"] = result.get("error")

        metadata_path.write_text(
            json.dumps(submission_data, indent=2),
            encoding="utf-8"
        )

        return InspectionResponse(
            success=result.get("success", False),
            inspection_id=inspection_id,
            status=submission_data["status"],
            vision_analysis=result.get("vision_analysis"),
            maintenance_work_order=result.get(
                "maintenance_work_order"
            ),
            generated_illustration=result.get(
                "generated_illustration"
            ),
            human_review_required=True,
            error=result.get("error")
        )

    except ModuleNotFoundError as error:
        submission_data["status"] = "modules_unavailable"
        metadata_path.write_text(
            json.dumps(submission_data, indent=2),
            encoding="utf-8"
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "AI modules are not available on this branch yet. "
                f"Missing module: {error.name}"
            )
        )

    except Exception as error:
        submission_data["status"] = "failed"
        submission_data["error"] = str(error)

        metadata_path.write_text(
            json.dumps(submission_data, indent=2),
            encoding="utf-8"
        )

        raise HTTPException(
            status_code=500,
            detail="Inspection workflow failed. Check backend logs."
        )


@router.get("/inspections/{inspection_id}/illustration")
def get_inspection_illustration(inspection_id: str):
    try:
        validated_id = UUID(inspection_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid inspection ID."
        )

    illustration_path = (
        INSPECTION_DIR
        / str(validated_id)
        / "maintenance_illustration.png"
    )

    if not illustration_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Generated illustration not found."
        )

    return FileResponse(
        path=illustration_path,
        media_type="image/png",
        filename="maintenance_reference_illustration.png"
    )