
# Vision Module - Integration Contract

## 1. Purpose

The Vision module analyses industrial component images and
returns structured visual inspection evidence.

It does not independently generate maintenance work orders,
assign maintenance priorities, or make final operational
decisions.

## 2. Implementation

- Client: VisionClient
- Provider: Google Gemini API
- Model: Configured through GEMINI_MODEL
- Output validation: Pydantic
- Main schema: InspectionReport

## 3. Input

The Vision module accepts:

- A local image path (str or pathlib.Path).
- Supported formats: PNG, JPEG and WEBP.
- Maximum file size: 15 MB.
- Minimum dimensions: 64 x 64.
- Maximum dimensions: 8192 x 8192.

## 4. Successful output

{
    "success": true,
    "model": "gemini-3.5-flash-lite",
    "analysis": {
        "component_type": "Identified component",
        "component_description": "Visual description",
        "physical_observations": [],
        "physical_abnormalities": [],
        "configuration_concerns": [],
        "image_quality": "Image quality description",
        "uncertainty_and_limitations": [],
        "recommended_verification": []
    },
    "image_metadata": {}
}

The analysis object follows the InspectionReport Pydantic schema.

## 5. Failed output

{
    "success": false,
    "error": "Description of the failure"
}

The calling module must check success before accessing analysis.

## 6. Usage

    from src.vision.vision_client import VisionClient

    vision = VisionClient()

    result = vision.analyze_image(
        "dataset/images/cable/cable_test_anomaly_021.png"
    )

    if result["success"]:
        inspection_report = result["analysis"]
    else:
        print(result["error"])

## 7. Interpretation guidelines

- Physical observations represent visible evidence.
- Physical abnormalities represent potential physical defects.
- Configuration concerns represent potential identification
  or arrangement issues.
- Possible implications are hypotheses, not confirmed failures.
- Recommended verification identifies checks requiring
  further investigation.
- Absence of a detected abnormality does not prove that
  a component is defect-free.

## 8. Integration responsibilities

Vision module:
- Image validation
- Visual analysis
- Structured output
- Uncertainty and verification recommendations

LLM reasoning module:
- Process operator complaints
- Combine visual evidence and complaint information
- Reason about possible maintenance issues
- Generate structured maintenance work orders
- Explain priority and recommendations

## 9. Constraints

- Ground-truth labels and defect masks must never be supplied
  to the production Vision inference pipeline.
- The Vision module must not claim hidden failures from images.
- Final maintenance decisions require human review.
