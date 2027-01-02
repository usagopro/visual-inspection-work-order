
from datasets import load_dataset

REPO_ID = "Voxel51/mvtec-ad"

def inspect_dataset():
    print("Connecting to Hugging Face...")

    try:
        dataset = load_dataset(
            REPO_ID,
            split="train",
            streaming=True
        )

        print("\nDATASET FEATURES:")
        print(dataset.features)

        print("\nINSPECTING FIRST 3 SAMPLES:")

        for i, sample in enumerate(dataset):
            if i >= 3:
                break

            print(f"\n--- SAMPLE {i + 1} ---")

            for key, value in sample.items():

                if key == "image":
                    print("Image type:", type(value))
                    print(
                        "Image dimensions:",
                        getattr(value, "size", None)
                    )
                else:
                    print(f"{key}: {repr(value)[:500]}")

        print("\nInspection completed.")

    except Exception as error:
        print("\nDATASET INSPECTION FAILED")
        print(type(error).__name__, str(error))


if __name__ == "__main__":
    inspect_dataset()
