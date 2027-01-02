
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image

# Load API configuration
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Select one MVTec test image
IMAGE_PATH = Path("dataset/images/cable/cable_test_anomaly_021.png")


def analyze_image():

    if not API_KEY:
        raise ValueError("Gemini API key not found.")

    if not IMAGE_PATH.exists():
        raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

    # Initialize Gemini client
    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=1),
            timeout=45000,
        ),
    )

    # Load image
    image = Image.open(IMAGE_PATH).convert("RGB")


    prompt = """
    You are an industrial visual inspection assistant.

    Analyze the provided industrial component image carefully.
    Your objective is to identify physical abnormalities AND
    configuration or maintainability concerns.

    Follow these inspection principles:

    1. PHYSICAL ABNORMALITIES
    Identify visible physical irregularities such as:
    - Damaged or deformed insulation
    - Separated or protruding conductor strands
    - Cracks, corrosion, melting or discoloration
    - Missing or damaged components

    2. CONFIGURATION AND IDENTIFICATION CONCERNS
    Identify potentially problematic configurations such as:
    - Multiple conductors with identical insulation colours
    - Unexpected component counts or arrangements
    - Missing visible identification markings
    - Ambiguous component identification

    Important:
    - Identical conductor colours are NOT automatically defects
    or evidence of regulatory non-compliance.
    - Report repeated colours as potential identification
    concerns when they could create ambiguity.
    - Do not infer electrical connectivity or conductor function
    from insulation colour alone.
    - Do not claim a safety or standards violation without
    the applicable specification or supporting evidence.

    3. EVIDENCE AND REASONING
    Clearly distinguish:
    - Directly observable characteristics
    - Potential abnormalities
    - Possible operational implications
    - Information requiring further verification

    4. UNCERTAINTY
    - Never invent abnormalities.
    - Never infer hidden failures from a photograph.
    - Do not assume a component is defective merely because
    its appearance differs from an expected configuration.
    - If evidence is insufficient, explicitly say so.

    FEW-SHOT EXAMPLES:

    Example 1:
    Observation: Two conductors have identical blue insulation.
    Assessment: Potential conductor identification ambiguity.
    Conclusion: This is a configuration concern, not a
    confirmed physical defect. Verify against cable specifications,
    identification markings and wiring documentation.

    Example 2:
    Observation: Several copper strands visibly protrude
    away from the main conductor bundle.
    Assessment: Potential physical irregularity.
    Conclusion: Report the visible condition and its location.
    Do not independently determine its severity or electrical
    consequences from the photograph alone.

    NOW INSPECT THE PROVIDED IMAGE.

    Return these sections:

    1. Component identification
    2. General visual appearance
    3. Directly observable physical characteristics
    4. Potential physical abnormalities
    5. Configuration and identification concerns
    6. Approximate locations of concerns
    7. Possible operational implications
    8. Image quality and visibility
    9. Uncertainty and limitations
    10. Recommended verification steps

    Keep observations factual, specific and concise.
    """


    try:
        print(f"Analyzing image using {MODEL}...", flush=True)

        response = client.models.generate_content(
            model=MODEL,
            contents=[prompt, image],
        )

        print("\n========== VISION ANALYSIS ==========\n")

        if response.text:
            print(response.text)
        else:
            print("The model returned no text.")

        print("\n=====================================")

    except Exception as error:
        print(f"\nVision analysis failed: {type(error).__name__}")
        print(str(error))

    finally:
        image.close()


if __name__ == "__main__":
    analyze_image()
