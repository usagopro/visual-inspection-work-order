
import hashlib
import json
import os
import random
import subprocess
import time

from datetime import datetime, timezone
from pathlib import Path

from src.vision.vision_client import VisionClient
from src.vision.prompts.prompt_builder import build_inspection_prompt


DATASET_DIR = Path("dataset/images")
OUTPUT_DIR = Path("reports")

RESULTS_FILE = OUTPUT_DIR / "vision_full_v2_results.json"
METADATA_FILE = OUTPUT_DIR / "vision_full_v2_metadata.json"

MAX_ATTEMPTS = 4
REQUEST_DELAY = 2
MAX_CONSECUTIVE_EXHAUSTED_IMAGES = 5


def get_prompt_hash():
    prompt = build_inspection_prompt()
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def get_git_commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True
        ).strip()
    except Exception:
        return "unknown"


def collect_test_images():
    images = []

    for category_dir in sorted(DATASET_DIR.iterdir()):
        if not category_dir.is_dir():
            continue

        for label in ["normal", "anomaly"]:
            images.extend(
                sorted(category_dir.glob(f"*_test_{label}_*.png"))
            )

    return images


def load_results():
    if not RESULTS_FILE.exists():
        return []

    with RESULTS_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def save_results(results):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    temporary_file = RESULTS_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    os.replace(temporary_file, RESULTS_FILE)


def save_metadata(metadata):
    temporary_file = METADATA_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4, ensure_ascii=False)

    os.replace(temporary_file, METADATA_FILE)


def is_transient_error(error_message):
    message = error_message.lower()

    transient_indicators = [
        "429",
        "resource_exhausted",
        "rate limit",
        "500",
        "502",
        "503",
        "504",
        "unavailable",
        "internal server error",
        "service unavailable",
        "deadline exceeded",
        "timeout",
        "timed out",
        "connection reset",
        "connection aborted",
        "connection error",
        "temporarily unavailable",
    ]

    return any(
        indicator in message
        for indicator in transient_indicators
    )


def get_retry_delay(error_message, attempt):
    message = error_message.lower()

    if "429" in message or "resource_exhausted" in message:
        base_delay = 30
    else:
        base_delay = 5

    return min(base_delay * (2 ** (attempt - 1)), 120)


def analyse_with_retries(vision, image_path):
    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:
            result = vision.analyze_image(image_path)

        except Exception as error:
            result = {
                "success": False,
                "error": f"{type(error).__name__}: {error}"
            }

        if result.get("success"):
            return result, True

        error_message = result.get(
            "error",
            "Unknown error"
        )

        if not is_transient_error(error_message):
            print("  Non-transient failure:", error_message)
            return result, False

        if attempt == MAX_ATTEMPTS:
            print("  Maximum retry attempts reached.")
            print("  Last error:", error_message)
            return result, True

        delay = get_retry_delay(error_message, attempt)

        # Add small random jitter to avoid synchronized retries.
        delay += random.uniform(0, 2)

        print(
            f"  Temporary API failure "
            f"(attempt {attempt}/{MAX_ATTEMPTS})."
        )
        print(f"  Retrying in {delay:.1f} seconds...")

        time.sleep(delay)

    return {
        "success": False,
        "error": "Unexpected retry termination."
    }, False


def main():
    images = collect_test_images()

    if not images:
        print("No test images found.")
        return

    prompt_hash = get_prompt_hash()
    git_commit = get_git_commit()

    metadata = {
        "experiment": "Vision full test-set evaluation",
        "model": os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        ),
        "git_commit": git_commit,
        "prompt_sha256": prompt_hash,
        "dataset_split": "test",
        "expected_images": len(images),
        "started_at": datetime.now(timezone.utc).isoformat(),
        "max_attempts_per_image": MAX_ATTEMPTS,
    }

    existing_results = load_results()

    # Protect existing results from accidental mixing
    # across different prompt or code versions.
    if existing_results:
        existing_metadata = (
            json.loads(METADATA_FILE.read_text(encoding="utf-8"))
            if METADATA_FILE.exists()
            else None
        )

        if not existing_metadata:
            raise RuntimeError(
                "Existing results have no metadata. "
                "Move them aside before starting this experiment."
            )

        if (
            existing_metadata.get("prompt_sha256") != prompt_hash
            or existing_metadata.get("git_commit") != git_commit
            or existing_metadata.get("model") != metadata["model"]
        ):
            raise RuntimeError(
                "Existing evaluation results belong to a different "
                "experiment version. Do not mix results. "
                "Move the old result files aside before starting."
            )

    elif METADATA_FILE.exists():
        existing_metadata = json.loads(
            METADATA_FILE.read_text(encoding="utf-8")
        )

        if (
            existing_metadata.get("prompt_sha256") != prompt_hash
            or existing_metadata.get("git_commit") != git_commit
            or existing_metadata.get("model") != metadata["model"]
        ):
            raise RuntimeError(
                "Existing metadata belongs to another experiment. "
                "Move the old metadata file aside before starting."
            )

    else:
        save_metadata(metadata)

    completed_ids = {
        Path(record["image"]).stem
        for record in existing_results
        if record.get("success")
    }

    pending_images = [
        image for image in images
        if image.stem not in completed_ids
    ]

    print("\n========== VISION EVALUATION ==========")
    print("Git commit:", git_commit)
    print("Prompt SHA256:", prompt_hash)
    print("Total test images:", len(images))
    print("Already completed:", len(completed_ids))
    print("Remaining:", len(pending_images))
    print("Maximum attempts per image:", MAX_ATTEMPTS)

    if not pending_images:
        print("\nAll images have already been evaluated.")
        return

    vision = VisionClient()

    consecutive_exhausted = 0

    for index, image_path in enumerate(pending_images, start=1):

        print(
            f"\n[{index}/{len(pending_images)}] "
            f"Inspecting {image_path.name}"
        )

        result, exhausted_transient = analyse_with_retries(
            vision,
            image_path
        )

        record = {
            "image": str(image_path),
            **result,
            "evaluation_timestamp": (
                datetime.now(timezone.utc).isoformat()
            )
        }

        # Replace an older failed record if this image
        # is being retried in a resumed experiment.
        existing_results = [
            item for item in existing_results
            if Path(item["image"]).stem != image_path.stem
        ]

        existing_results.append(record)

        # Save immediately after every completed image.
        save_results(existing_results)

        if result.get("success"):
            consecutive_exhausted = 0

            analysis = result["analysis"]

            print("  SUCCESS")
            print("  Component:", analysis["component_type"])
            print(
                "  Abnormalities:",
                len(analysis["physical_abnormalities"])
            )

        else:
            if exhausted_transient:
                consecutive_exhausted += 1
            else:
                consecutive_exhausted = 0

            print("  FAILED:", result.get("error"))

        if (
            consecutive_exhausted
            >= MAX_CONSECUTIVE_EXHAUSTED_IMAGES
        ):
            print(
                "\nStopping safely: too many consecutive "
                "images exhausted their transient-error retries."
            )
            print("Completed results have been saved.")
            print("Run this script again when the API is available.")
            break

        time.sleep(REQUEST_DELAY)

    successful = sum(
        record.get("success", False)
        for record in existing_results
    )

    failed = len(existing_results) - successful

    print("\n========== EVALUATION STATUS ==========")
    print("Successful images:", successful)
    print("Failed images:", failed)
    print("Expected images:", len(images))
    print("Results saved:", RESULTS_FILE)


if __name__ == "__main__":
    main()
