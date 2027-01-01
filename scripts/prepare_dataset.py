
import csv
import json
import random
import shutil
from collections import defaultdict
from pathlib import Path

from huggingface_hub import hf_hub_download


# --------------------------------------------------
# Configuration
# --------------------------------------------------

REPO_ID = "Voxel51/mvtec-ad"
CATEGORIES = ["cable", "metal_nut", "screw"]

TRAIN_NORMAL_COUNT = 10
TEST_NORMAL_COUNT = 10
ANOMALY_COUNT = 20

RANDOM_SEED = 42

DATASET_DIR = Path("dataset")
IMAGES_DIR = DATASET_DIR / "images"
MASKS_DIR = DATASET_DIR / "masks"
METADATA_DIR = DATASET_DIR / "metadata"


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def download_hf_file(repo_path):
    """Download one file from the Hugging Face dataset."""
    return Path(
        hf_hub_download(
            repo_id=REPO_ID,
            filename=repo_path,
            repo_type="dataset"
        )
    )


def select_random(records, count, rng):
    """Select a deterministic random subset."""
    records = sorted(records, key=lambda x: x["filepath"])

    if len(records) < count:
        raise ValueError(
            f"Requested {count} samples, but only "
            f"{len(records)} are available."
        )

    return rng.sample(records, count)


def select_balanced_anomalies(records, count, rng):
    """Distribute anomaly samples across defect types."""
    grouped = defaultdict(list)

    for record in records:
        defect = record["defect"]["label"]
        grouped[defect].append(record)

    defect_types = sorted(grouped.keys())

    base, remainder = divmod(count, len(defect_types))

    selected = []

    for index, defect in enumerate(defect_types):
        quota = base + (1 if index < remainder else 0)

        selected.extend(
            select_random(grouped[defect], quota, rng)
        )

    return selected


# --------------------------------------------------
# Main dataset preparation
# --------------------------------------------------

def main():

    rng = random.Random(RANDOM_SEED)

    # Create directories
    for category in CATEGORIES:
        (IMAGES_DIR / category).mkdir(
            parents=True, exist_ok=True
        )
        (MASKS_DIR / category).mkdir(
            parents=True, exist_ok=True
        )

    METADATA_DIR.mkdir(parents=True, exist_ok=True)

    print("Downloading dataset metadata...")

    metadata_path = download_hf_file("samples.json")

    with open(metadata_path, "r", encoding="utf-8") as file:
        samples = json.load(file)["samples"]

    selected_samples = []

    # Select records category by category
    for category in CATEGORIES:

        category_records = [
            item for item in samples
            if item["category"]["label"] == category
        ]

        train_normal = [
            item for item in category_records
            if item["split"] == "train"
            and item["defect"]["label"] == "good"
        ]

        test_normal = [
            item for item in category_records
            if item["split"] == "test"
            and item["defect"]["label"] == "good"
        ]

        test_anomalies = [
            item for item in category_records
            if item["split"] == "test"
            and item["defect"]["label"] != "good"
        ]

        chosen_train = select_random(
            train_normal, TRAIN_NORMAL_COUNT, rng
        )

        chosen_test_normal = select_random(
            test_normal, TEST_NORMAL_COUNT, rng
        )

        chosen_anomalies = select_balanced_anomalies(
            test_anomalies, ANOMALY_COUNT, rng
        )

        selected_samples.extend(
            (category, "train_normal", item)
            for item in chosen_train
        )

        selected_samples.extend(
            (category, "test_normal", item)
            for item in chosen_test_normal
        )

        selected_samples.extend(
            (category, "test_anomaly", item)
            for item in chosen_anomalies
        )

        print(
            f"{category}: selected "
            f"{len(chosen_train)} train normal, "
            f"{len(chosen_test_normal)} test normal, "
            f"{len(chosen_anomalies)} anomalies"
        )

    # Download selected images and masks
    manifest = []
    ground_truth = {}

    print("\nDownloading selected images and masks...")

    for category, group, record in selected_samples:

        sample_id = (
            f"{category}_{group}_{len(manifest) + 1:03d}"
        )

        # Download original image
        source_image = download_hf_file(record["filepath"])

        image_filename = sample_id + source_image.suffix
        destination_image = IMAGES_DIR / category / image_filename

        shutil.copy2(source_image, destination_image)

        relative_image_path = destination_image.as_posix()

        mask_relative_path = None

        # Download mask only when available
        mask_info = record.get("defect_mask")

        if mask_info and mask_info.get("mask_path"):

            source_mask = download_hf_file(
                mask_info["mask_path"]
            )

            mask_filename = sample_id + "_mask" + source_mask.suffix

            destination_mask = MASKS_DIR / category / mask_filename

            shutil.copy2(source_mask, destination_mask)

            mask_relative_path = destination_mask.as_posix()

        # Public inventory: no defect label
        manifest.append({
            "sample_id": sample_id,
            "category": category,
            "sample_group": group,
            "original_split": record["split"],
            "image_path": relative_image_path,
            "has_mask": mask_relative_path is not None
        })

        # Evaluation-only ground truth
        ground_truth[sample_id] = {
            "category": category,
            "defect_label": record["defect"]["label"],
            "original_image_path": record["filepath"],
            "mask_path": mask_relative_path,
            "original_mask_path": (
                mask_info["mask_path"] if mask_info else None
            )
        }

    # Save manifest
    manifest_path = METADATA_DIR / "samples.csv"

    with open(
        manifest_path, "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=manifest[0].keys()
        )

        writer.writeheader()
        writer.writerows(manifest)

    # Save ground truth separately
    ground_truth_path = METADATA_DIR / "ground_truth.json"

    with open(
        ground_truth_path, "w", encoding="utf-8"
    ) as file:

        json.dump(ground_truth, file, indent=4)

    print("\nDATASET PREPARATION COMPLETED")
    print(f"Total images: {len(manifest)}")
    print(f"Images directory: {IMAGES_DIR}")
    print(f"Masks directory: {MASKS_DIR}")
    print(f"Manifest: {manifest_path}")
    print(f"Ground truth: {ground_truth_path}")


if __name__ == "__main__":
    main()
