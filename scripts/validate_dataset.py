
import csv
import json
from collections import Counter
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent.parent

MANIFEST_PATH = ROOT / "dataset/metadata/samples.csv"
GROUND_TRUTH_PATH = ROOT / "dataset/metadata/ground_truth.json"

EXPECTED_IMAGES = 120
EXPECTED_MASKS = 60

EXPECTED_DISTRIBUTION = {
    ("cable", "train_normal"): 10,
    ("cable", "test_normal"): 10,
    ("cable", "test_anomaly"): 20,
    ("metal_nut", "train_normal"): 10,
    ("metal_nut", "test_normal"): 10,
    ("metal_nut", "test_anomaly"): 20,
    ("screw", "train_normal"): 10,
    ("screw", "test_normal"): 10,
    ("screw", "test_anomaly"): 20,
}


def main():

    errors = []

    with open(MANIFEST_PATH, encoding="utf-8") as file:
        manifest = list(csv.DictReader(file))

    with open(GROUND_TRUTH_PATH, encoding="utf-8") as file:
        ground_truth = json.load(file)

    print("Starting dataset validation...\n")

    # 1. Check sample count
    if len(manifest) != EXPECTED_IMAGES:
        errors.append(
            f"Expected {EXPECTED_IMAGES} records, found {len(manifest)}"
        )

    # 2. Check unique IDs
    sample_ids = [row["sample_id"] for row in manifest]

    if len(sample_ids) != len(set(sample_ids)):
        errors.append("Duplicate sample IDs found.")

    # 3. Check category and split distribution
    distribution = Counter(
        (row["category"], row["sample_group"])
        for row in manifest
    )

    if distribution != Counter(EXPECTED_DISTRIBUTION):
        errors.append("Sample distribution does not match expected counts.")

    # 4. Check physical image and mask files
    image_count = 0
    mask_count = 0

    for row in manifest:

        sample_id = row["sample_id"]
        image_path = ROOT / row["image_path"]

        if not image_path.is_file():
            errors.append(f"Missing image: {sample_id}")
            continue

        try:
            with Image.open(image_path) as image:
                image.verify()

            with Image.open(image_path) as image:
                image_size = image.size

            image_count += 1

        except Exception as exc:
            errors.append(f"Unreadable image {sample_id}: {exc}")
            continue

        truth = ground_truth.get(sample_id)

        if truth is None:
            errors.append(f"Missing ground truth: {sample_id}")
            continue

        mask_relative_path = truth.get("mask_path")
        is_anomaly = row["sample_group"] == "test_anomaly"

        if is_anomaly and not mask_relative_path:
            errors.append(f"Anomaly has no mask: {sample_id}")
            continue

        if not is_anomaly and mask_relative_path:
            errors.append(f"Normal sample unexpectedly has a mask: {sample_id}")
            continue

        if mask_relative_path:

            mask_path = ROOT / mask_relative_path

            if not mask_path.is_file():
                errors.append(f"Missing mask: {sample_id}")
                continue

            try:
                with Image.open(mask_path) as mask:
                    mask.verify()

                with Image.open(mask_path) as mask:
                    mask_size = mask.size

                mask_count += 1

                if image_size != mask_size:
                    errors.append(
                        f"Image/mask dimension mismatch: {sample_id}"
                    )

            except Exception as exc:
                errors.append(f"Unreadable mask {sample_id}: {exc}")

    # 5. Check ground-truth record count
    if len(ground_truth) != EXPECTED_IMAGES:
        errors.append(
            f"Expected {EXPECTED_IMAGES} ground-truth records, "
            f"found {len(ground_truth)}"
        )

    # 6. Final summary
    print(f"Manifest records: {len(manifest)}")
    print(f"Readable images: {image_count}")
    print(f"Readable masks: {mask_count}")
    print(f"Ground-truth records: {len(ground_truth)}")

    print("\nSample distribution:")

    for key, count in sorted(distribution.items()):
        print(f"{key[0]:12} {key[1]:15} {count}")

    print("\nVALIDATION RESULT")

    if errors:
        print(f"FAILED: {len(errors)} issue(s) found.")

        for error in errors:
            print(f"- {error}")

    else:
        print("PASSED: All dataset integrity checks completed.")


if __name__ == "__main__":
    main()
