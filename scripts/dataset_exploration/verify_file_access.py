from huggingface_hub import hf_hub_download
from PIL import Image
import json

REPO_ID = "Voxel51/mvtec-ad"

# Download metadata (already cached if previously downloaded)
metadata_path = hf_hub_download(
    repo_id=REPO_ID,
    filename="samples.json",
    repo_type="dataset"
)

with open(metadata_path, "r") as file:
    samples = json.load(file)["samples"]

# Pick one anomalous sample from each category
categories = ["cable", "metal_nut", "screw"]

for category in categories:
    sample = next(
        item for item in samples
        if item["category"]["label"] == category
        and item["split"] == "test"
        and item["defect"]["label"] != "good"
    )

    print(f"\nCategory: {category}")
    print(f"Defect: {sample['defect']['label']}")

    # Retrieve original image
    image_path = hf_hub_download(
        repo_id=REPO_ID,
        filename=sample["filepath"],
        repo_type="dataset"
    )

    with Image.open(image_path) as image:
        print(f"Image: {image.size}, {image.format}")

    # Retrieve corresponding defect mask
    mask_path = hf_hub_download(
        repo_id=REPO_ID,
        filename=sample["defect_mask"]["mask_path"],
        repo_type="dataset"
    )

    with Image.open(mask_path) as mask:
        print(f"Mask: {mask.size}, {mask.format}")

print("\nFile access verification completed.")