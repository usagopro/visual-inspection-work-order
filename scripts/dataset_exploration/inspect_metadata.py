
import json
from huggingface_hub import hf_hub_download

REPO_ID = "Voxel51/mvtec-ad"

def inspect_metadata():
    print("Downloading metadata catalog only...")

    path = hf_hub_download(
        repo_id=REPO_ID,
        filename="samples.json",
        repo_type="dataset"
    )

    print("Metadata downloaded:", path)

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("\nTOP-LEVEL TYPE:", type(data).__name__)

    if isinstance(data, dict):
        print("TOP-LEVEL KEYS:", list(data.keys()))

        if "samples" in data:
            records = data["samples"]
        else:
            records = data

    else:
        records = data

    print("\nRECORD COLLECTION TYPE:", type(records).__name__)

    if isinstance(records, list):
        print("NUMBER OF RECORDS:", len(records))

        if records:
            print("\nFIRST SAMPLE:")
            print(json.dumps(records[0], indent=2)[:5000])

    elif isinstance(records, dict):
        print("\nFIRST RECORD:")
        first_key = next(iter(records))
        print("Key:", first_key)
        print(json.dumps(records[first_key], indent=2)[:5000])

if __name__ == "__main__":
    inspect_metadata()
