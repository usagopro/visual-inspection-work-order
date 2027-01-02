GENERATION_PROMPT = """
Create a professional industrial technical illustration.

Component: {component_type}
Issue: {issue_description}
Illustration type: {illustration_type}

Inspection context:
{additional_context}

Safety notes:
{safety_notes}

Requirements:
- Preserve the component's observed identity, geometry and orientation.
- Prioritize reported physical abnormalities and observations.
- Distinguish confirmed visual observations from uncertain findings.
- Never turn suspected defects into confirmed damage.
- Do not invent measurements, specifications or unavailable details.
- Use realistic proportions and a clean engineering illustration style.
- Use a neutral background.
- Do not depict unsafe maintenance practices.
- Do not represent this as an actual inspection photograph.
- This is a reference illustration, not a reconstruction of the original image.

Clearly display: "AI-GENERATED REFERENCE ILLUSTRATION"

Generate the illustration only.
"""