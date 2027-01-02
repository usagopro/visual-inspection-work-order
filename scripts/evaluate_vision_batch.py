
import json
from pathlib import Path

from src.vision.vision_client import VisionClient


DATASET_DIR = Path("dataset/images")
OUTPUT_DIR = Path("reports")
OUTPUT_FILE = OUTPUT_DIR / "vision_batch_results.json"

SAMPLES_PER_GROUP = 2


def collect_test_images():
    selected_images = []

    for category_dir in sorted(DATASET_DIR.iterdir()):
        if not category_dir.is_dir():
            continue

        for label in ["normal", "anomaly"]:
            pattern = f"*_test_{label}_*.png"

            images = sorted(category_dir.glob(pattern))
            selected_images.extend(images[:SAMPLES_PER_GROUP])

    return selected_images


def main():
    images = collect_test_images()

    if not images:
        print("No test images found.")
        return

    print(f"Found {len(images)} images for evaluation.")

    vision = VisionClient()
    results = []

    successful = 0
    failed = 0

    for index, image_path in enumerate(images, start=1):
        print(f"\n[{index}/{len(images)}] Inspecting: {image_path.name}")

        result = vision.analyze_image(image_path)

        record = {
            "image": str(image_path),
            **result
        }

        results.append(record)

        if result["success"]:
            successful += 1

            report = result["analysis"]

            print("  Component:", report["component_type"])
            print(
                "  Physical abnormalities:",
                len(report["physical_abnormalities"])
            )
            print(
                "  Configuration concerns:",
                len(report["configuration_concerns"])
            )
        else:
            failed += 1
            print("  Failed:", result["error"])

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\n========== BATCH EVALUATION SUMMARY ==========")
    print("Total images:", len(images))
    print("Successful:", successful)
    print("Failed:", failed)
    print("Results saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
