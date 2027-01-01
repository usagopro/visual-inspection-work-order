
import json

from src.vision.vision_client import VisionClient


IMAGE_PATH = (
    "dataset/images/metal_nut/metal_nut_test_anomaly_061.png"
)

# IMAGE_PATH = "dataset/images/cable/nonexistent.png"


def main():

    print("Initializing Vision Client...")

    vision = VisionClient()

    print("Vision Client initialized.")
    print("\nStarting industrial image inspection...\n")

    result = vision.analyze_image(IMAGE_PATH)

    if not result["success"]:
        print("Analysis failed:")
        print(result["error"])
        return

    print("Analysis successful!")
    print("Model:", result["model"])
    print("Image metadata:", result["image_metadata"])

    print("\n========== INSPECTION REPORT ==========\n")


    print(json.dumps(
        result["analysis"],
        indent=4,
        ensure_ascii=False
    ))
    print("\n=======================================")


if __name__ == "__main__":
    main()
