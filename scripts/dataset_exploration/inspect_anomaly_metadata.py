
import json
from collections import defaultdict
from huggingface_hub import hf_hub_download

def main():
    path = hf_hub_download(
        repo_id="Voxel51/mvtec-ad",
        filename="samples.json",
        repo_type="dataset"
    )

    with open(path, "r", encoding="utf-8") as f:
        samples = json.load(f)["samples"]

    targets = ["cable", "screw", "metal_nut"]

    counts = defaultdict(int)
    examples = {}

    for sample in samples:
        category = sample["category"]["label"]
        defect = sample["defect"]["label"]
        split = sample["split"]

        if category not in targets:
            continue

        counts[(category, split, defect)] += 1

        if split == "test" and defect != "good":
            examples.setdefault(category, sample)

    print("\nCATEGORY / SPLIT / DEFECT COUNTS")

    for (category, split, defect), count in sorted(counts.items()):
        print(f"{category:12} {split:6} {defect:25} {count}")

    print("\nANOMALOUS SAMPLE RECORDS")

    for category, sample in examples.items():
        print(f"\n--- {category} ---")
        print(json.dumps(sample, indent=2)[:6000])

if __name__ == "__main__":
    main()
