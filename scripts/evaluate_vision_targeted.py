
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


OUTPUT_DIR = Path("reports")

RESULTS_FILE = OUTPUT_DIR / "vision_targeted_v2_results.json"
METADATA_FILE = OUTPUT_DIR / "vision_targeted_v2_metadata.json"

MAX_ATTEMPTS = 4
REQUEST_DELAY = 2
MAX_CONSECUTIVE_EXHAUSTED_IMAGES = 5


# Selected from the previous V1 evaluation:
# 22 false negatives and 3 false positives.
TARGET_SAMPLE_IDS = [
    # Cable anomalies
    "cable_test_anomaly_024",
    "cable_test_anomaly_025",
    "cable_test_anomaly_026",
    "cable_test_anomaly_029",
    "cable_test_anomaly_035",
    "cable_test_anomaly_039",

    # Metal-nut anomalies
    "metal_nut_test_anomaly_064",
    "metal_nut_test_anomaly_066",
    "metal_nut_test_anomaly_067",
    "metal_nut_test_anomaly_071",
    "metal_nut_test_anomaly_072",
    "metal_nut_test_anomaly_073",
    "metal_nut_test_anomaly_074",
    "metal_nut_test_anomaly_075",
    "metal_nut_test_anomaly_078",

    # Screw anomalies
    "screw_test_anomaly_104",
    "screw_test_anomaly_105",
    "screw_test_anomaly_106",
    "screw_test_anomaly_107",
    "screw_test_anomaly_108",
    "screw_test_anomaly_115",
    "screw_test_anomaly_118",

    # Normal samples previously flagged as abnormal
    "cable_test_normal_012",
    "screw_test_normal_092",
    "screw_test_normal_095",
]


def get_prompt_hash():
    prompt = build_inspection_prompt()
    return hashlib.sha256(
        prompt.encode("utf-8")
    ).hexdigest()


def get_git_commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True
        ).strip()
    except Exception:
        return "unknown"


def collect_target_images():
    dataset_dir = Path("dataset/images")
    image_lookup = {}

    for category_dir in dataset_dir.iterdir():
        if not category_dir.is_dir():
            continue

        for image_path in category_dir.glob("*.png"):
            image_lookup[image_path.stem] = image_path

    missing_ids = [
        sample_id
        for sample_id in TARGET_SAMPLE_IDS
        if sample_id not in image_lookup
    ]

    if missing_ids:
        raise FileNotFoundError(
            "The following target images were not found:\n"
            + "\n".join(missing_ids)
        )

    return [
        image_lookup[sample_id]
        for sample_id in TARGET_SAMPLE_IDS
    ]


def load_results():
    if not RESULTS_FILE.exists():
        return []

    with RESULTS_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def save_results(results):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    temporary_file = RESULTS_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    os.replace(temporary_file, RESULTS_FILE)


def save_metadata(metadata):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    temporary_file = METADATA_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            metadata,
            file,
            indent=4,
            ensure_ascii=False
        )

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

    return min(
        base_delay * (2 ** (attempt - 1)),
        120
    )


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
    images = collect_target_images()

    prompt_hash = get_prompt_hash()
    git_commit = get_git_commit()

    model = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    metadata = {
        "experiment": "Vision targeted V2 evaluation",
        "model": model,
        "git_commit": git_commit,
        "prompt_sha256": prompt_hash,
        "dataset_split": "test",
        "expected_images": len(images),
        "target_sample_ids": TARGET_SAMPLE_IDS,
        "started_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "max_attempts_per_image": MAX_ATTEMPTS,
    }

    existing_results = load_results()

    if RESULTS_FILE.exists() and not METADATA_FILE.exists():
        raise RuntimeError(
            "Results exist without metadata. "
            "Move both experiment files aside before restarting."
        )

    if METADATA_FILE.exists():
        existing_metadata = json.loads(
            METADATA_FILE.read_text(encoding="utf-8")
        )

        if (
            existing_metadata.get("prompt_sha256") != prompt_hash
            or existing_metadata.get("git_commit") != git_commit
            or existing_metadata.get("model") != model
            or existing_metadata.get("target_sample_ids")
            != TARGET_SAMPLE_IDS
        ):
            raise RuntimeError(
                "Existing experiment belongs to a different "
                "prompt, code version, model or sample selection. "
                "Do not mix results. Move the old V2 result and "
                "metadata files aside before starting a new run."
            )

    else:
        save_metadata(metadata)

    completed_ids = {
        Path(record["image"]).stem
        for record in existing_results
        if record.get("success")
    }

    pending_images = [
        image
        for image in images
        if image.stem not in completed_ids
    ]

    print("\n========== TARGETED VISION V2 ==========")
    print("Git commit:", git_commit)
    print("Prompt SHA256:", prompt_hash)
    print("Target images:", len(images))
    print("Already completed:", len(completed_ids))
    print("Remaining:", len(pending_images))

    if not pending_images:
        print("\nAll target images have already been evaluated.")
        return

    vision = VisionClient()
    consecutive_exhausted = 0

    for index, image_path in enumerate(
        pending_images,
        start=1
    ):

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
            "evaluation_timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        existing_results = [
            item
            for item in existing_results
            if Path(item["image"]).stem != image_path.stem
        ]

        existing_results.append(record)

        # Save immediately after every image.
        save_results(existing_results)

        if result.get("success"):
            consecutive_exhausted = 0
            analysis = result["analysis"]

            print("  SUCCESS")
            print("  Component:", analysis["component_type"])
            print(
                "  Physical abnormalities:",
                len(analysis["physical_abnormalities"])
            )
            print(
                "  Configuration concerns:",
                len(analysis["configuration_concerns"])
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
                "\nStopping safely after consecutive "
                "transient failures."
            )
            print("Completed results have been saved.")
            break

        time.sleep(REQUEST_DELAY)

    successful = sum(
        record.get("success", False)
        for record in existing_results
    )

    failed = len(existing_results) - successful

    print("\n========== TARGETED EVALUATION STATUS ==========")
    print("Successful:", successful)
    print("Failed:", failed)
    print("Expected:", len(images))
    print("Results:", RESULTS_FILE)
    print("Metadata:", METADATA_FILE)


if __name__ == "__main__":
    main()
