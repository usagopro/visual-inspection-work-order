
"""
Few-shot examples for high-sensitivity industrial visual
quality inspection.

These examples demonstrate how to identify and report
small physical, geometric, surface and configuration
deviations without inventing defects.
"""

FEW_SHOT_EXAMPLES = [

    {
        "type": "normal_component",
        "observation": (
            "The component has a consistent visible shape. "
            "Its repeated structural features appear uniform, "
            "and no obvious surface damage or missing parts "
            "are visible."
        ),
        "assessment": (
            "No visible physical or configuration abnormality "
            "established from the inspected image."
        ),
        "conclusion": (
            "Describe the observed condition. Do not invent "
            "defects merely to produce an abnormality finding. "
            "Mention relevant limitations of visual inspection."
        )
    },

    {
        "type": "minor_surface_defect",
        "observation": (
            "A small scratch, ink mark or surface imperfection "
            "is visible on an otherwise intact manufactured "
            "component."
        ),
        "assessment": (
            "Potential surface-quality abnormality."
        ),
        "conclusion": (
            "Report the imperfection even if it appears minor. "
            "Describe its location and visible characteristics. "
            "Do not assume that it affects functionality or "
            "automatically violates manufacturing specifications."
        )
    },

    {
        "type": "geometric_deviation",
        "observation": (
            "A manufactured component has an unexpected "
            "protrusion, dent, deformation or irregularity "
            "in one of its geometric features."
        ),
        "assessment": (
            "Potential geometric or physical abnormality."
        ),
        "conclusion": (
            "Identify the affected feature, location and visible "
            "difference from the surrounding geometry. "
            "Recommend comparison with an approved reference "
            "or engineering drawing when necessary."
        )
    },

    {
        "type": "missing_component",
        "observation": (
            "An expected component position appears empty, "
            "with no visible component occupying that position."
        ),
        "assessment": (
            "Potential component-completeness and configuration "
            "abnormality."
        ),
        "conclusion": (
            "Report the empty position, its location and the "
            "visible evidence. Explain the possible implications "
            "cautiously and recommend verification against the "
            "intended component configuration."
        )
    },

    {
        "type": "configuration_inconsistency",
        "observation": (
            "Repeated components display different or repeated "
            "identification features, colours or arrangements."
        ),
        "assessment": (
            "Potential configuration or identification concern."
        ),
        "conclusion": (
            "Describe the actual visible arrangement and identify "
            "the inconsistency. Do not assume the expected "
            "configuration without a reference specification. "
            "Recommend verification against manufacturer "
            "documentation."
        )
    },

    {
        "type": "damaged_functional_geometry",
        "observation": (
            "A manufactured component has a visibly damaged "
            "tip, edge, thread or other feature that appears "
            "different from its intended regular geometry."
        ),
        "assessment": (
            "Potential geometric and functional-quality "
            "abnormality."
        ),
        "conclusion": (
            "Describe the affected feature and visible damage. "
            "Explain possible functional implications without "
            "claiming that the component has definitively failed."
        )
    },

    {
        "type": "insufficient_evidence",
        "observation": (
            "The relevant component region is obscured, blurry, "
            "poorly illuminated or insufficiently visible."
        ),
        "assessment": (
            "Insufficient visual evidence."
        ),
        "conclusion": (
            "Do not guess or invent abnormalities. Describe "
            "the inspection limitation and request a clearer "
            "image or additional inspection."
        )
    }
]


def get_examples() -> list:
    """
    Return generic examples applicable across supported
    industrial component categories.
    """
    return FEW_SHOT_EXAMPLES
