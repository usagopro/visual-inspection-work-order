
"""
Build complete prompts for industrial visual inspection.
"""

from src.vision.prompts.base_prompt import BASE_INSPECTION_PROMPT
from src.vision.prompts.examples import get_examples


OUTPUT_INSTRUCTIONS = """
Return the inspection assessment as a JSON object.

Use exactly these fields:

{
    "component_type": "Identified component",
    "component_description": "General visual appearance",

    "physical_observations": [
        {
            "observation": "Directly visible characteristic",
            "location": "Approximate location"
        }
    ],

    "physical_abnormalities": [
        {
            "description": "Potential physical abnormality",
            "evidence": "Supporting visual evidence",
            "location": "Approximate location",
            "possible_implications": [
                "Potential implication"
            ]
        }
    ],

    "configuration_concerns": [
        {
            "description": "Potential configuration concern",
            "evidence": "Supporting visual evidence",
            "location": "Approximate location",
            "possible_implications": [
                "Potential implication"
            ]
        }
    ],

    "image_quality": "Image quality assessment",

    "uncertainty_and_limitations": [
        "Limitation or uncertainty"
    ],

    "recommended_verification": [
        "Recommended verification step"
    ]
}

Important:
- Return valid JSON only.
- Use empty arrays when no abnormalities or concerns exist.
- Do not invent observations.
- Clearly distinguish visible evidence from possible implications.
- Do not claim a defect is confirmed without sufficient evidence.
- Do not omit required fields.
"""


def format_examples() -> str:
    """Convert generic few-shot examples into prompt text."""

    examples = get_examples()
    formatted_examples = []

    for index, example in enumerate(examples, start=1):
        formatted_examples.append(
            f"""
Example {index}: {example['type']}

Observation:
{example['observation']}

Assessment:
{example['assessment']}

Conclusion:
{example['conclusion']}
"""
        )

    return "\n".join(formatted_examples)


def build_inspection_prompt() -> str:
    """Combine instructions, examples and output requirements."""

    examples_text = format_examples()

    complete_prompt = f"""
{BASE_INSPECTION_PROMPT}

FEW-SHOT INSPECTION EXAMPLES:

{examples_text}

OUTPUT REQUIREMENTS:

{OUTPUT_INSTRUCTIONS}
"""

    return complete_prompt.strip()
