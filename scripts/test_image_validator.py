
from pathlib import Path

from src.vision.image_validator import validate_image, load_image


IMAGE_PATH = Path(
    "dataset/images/cable/cable_test_anomaly_021.png"
)


def main():

    print("Testing image validation...\n")

    result = validate_image(IMAGE_PATH)

    print("Validation result:")
    print(result)

    if not result["valid"]:
        print("\nImage validation failed.")
        return

    print("\nTesting image loading...")

    image = load_image(IMAGE_PATH)

    print("Image loaded successfully.")
    print("Image dimensions:", image.size)
    print("Image mode:", image.mode)

    image.close()


if __name__ == "__main__":
    main()
