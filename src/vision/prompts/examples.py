
"""
Generic few-shot examples for industrial visual inspection.

These examples demonstrate inspection reasoning patterns
that can be applied across different component categories.
"""

FEW_SHOT_EXAMPLES = [

    {
        "type": "normal",
        "observation": (
            "No obvious physical irregularities are visible "
            "in the inspected region."
        ),
        "assessment": (
            "No visible abnormality established from the image."
        ),
        "conclusion": (
            "Report the observed condition without inventing "
            "a defect. Mention limitations of visual inspection."
        )
    },

    {
        "type": "physical_anomaly",
        "observation": (
            "A component has visible deformation or damage "
            "in a specific region."
        ),
        "assessment": (
            "Potential physical abnormality."
        ),
        "conclusion": (
            "Describe the visible evidence and approximate "
            "location. Do not infer hidden failures or severity "
            "without further verification."
        )
    },

    {
        "type": "configuration_concern",
        "observation": (
            "Multiple components share an identical visible "
            "identification feature or show an unusual arrangement."
        ),
        "assessment": (
            "Potential configuration or identification concern."
        ),
        "conclusion": (
            "Explain the possible identification or maintenance "
            "implication. Verify against applicable specifications "
            "and documentation before declaring non-compliance."
        )
    },

    {
        "type": "insufficient_evidence",
        "observation": (
            "The relevant component region is obscured, blurry, "
            "or insufficiently visible."
        ),
        "assessment": (
            "Insufficient visual evidence."
        ),
        "conclusion": (
            "Do not guess or invent abnormalities. Request a "
            "clearer image or additional inspection."
        )
    }
]


def get_examples() -> list:
    """
    Return generic few-shot examples applicable across
    supported industrial component categories.
    """
    return FEW_SHOT_EXAMPLES
