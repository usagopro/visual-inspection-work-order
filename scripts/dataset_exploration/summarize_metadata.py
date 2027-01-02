
import json
from collections import Counter, defaultdict
from huggingface_hub import hf_hub_download

REPO_ID = "Voxel51/mvtec-ad"

def main():
    print("Loading metadata catalog...")

    path = hf_hub_download(
        repo_id=REPO_ID,
        filename="samples.json",
        repo_type="dataset"
    )

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    samples = data["samples"]

    category_counts = Counter()
    split_counts = Counter()
    defect_counts = Counter()

    category_split = defaultdict(Counter)
    category_defects = defaultdict(Counter)

    for sample in samples:
        category = sample["category"]["label"]
        defect = sample["defect"]["label"]
        split = sample["split"]

        category_counts[category] += 1
        split_counts[split] += 1
        defect_counts[defect] += 1

        category_split[category][split] += 1
        category_defects[category][defect] += 1

    print("\nTOTAL SAMPLES:", len(samples))

    print("\nCATEGORY DISTRIBUTION:")
    for category, count in sorted(category_counts.items()):
        print(f"{category:20} {count}")

    print("\nORIGINAL SPLIT DISTRIBUTION:")
    for split, count in sorted(split_counts.items()):
        print(f"{split:20} {count}")

    print("\nDEFECT LABEL DISTRIBUTION:")
    for defect, count in sorted(defect_counts.items()):
        print(f"{defect:20} {count}")

    print("\nCATEGORY-WISE SPLIT DISTRIBUTION:")
    for category in sorted(category_split):
        print(f"\n{category}:")
        for split, count in sorted(category_split[category].items()):
            print(f"  {split:15} {count}")

    print("\nDEFECT TYPES PER CATEGORY:")
    for category in sorted(category_defects):
        print(f"\n{category}:")
        for defect, count in sorted(
            category_defects[category].items()
        ):
            print(f"  {defect:20} {count}")

    print("\nTARGET CATEGORY COUNTS:")
    for target in ["cable", "screw", "metal_nut"]:
        print(f"{target}: {category_counts[target]}")

    print("\nFIRST 5 IMAGE PATHS:")
    for sample in samples[:5]:
        print(
            sample["category"]["label"],
            sample["defect"]["label"],
            sample["split"],
            sample["filepath"]
        )

if __name__ == "__main__":
    main()
